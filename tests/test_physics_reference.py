# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN MIF Plasma Jet Core — Python floor against the reference values

"""The Python floor meets the values of the published equations.

The table comes from ``tools/make_physics_reference.py``, which evaluates the
equations a second time with sixty decimal digits and imports nothing of the
package.
"""

from __future__ import annotations

import math
import runpy
import struct
from collections.abc import Callable
from dataclasses import astuple, replace
from decimal import localcontext
from pathlib import Path

import pytest
from make_physics_reference import CASES, DISTANCES, PI, TABLE, main, table
from physics_fixtures import anchor_configuration

from scpn_mif_plasma_jet_core.errors import DeviceConfigurationError
from scpn_mif_plasma_jet_core.parameters import JetArray
from scpn_mif_plasma_jet_core.physics import (
    ArrayInputs,
    adiabatic_temperature_gain,
    array_state,
    jet_half_angle_rad,
    require_convergence_ratio,
    stagnation_state,
)

ROOT = Path(__file__).resolve().parents[1]
LARGEST_DISTANCE = 16
"""Steps of binary64, the rounding of the longest formula with room to spare."""
Output = float


def _array(count: float, *inputs: float) -> tuple[Output, ...]:
    device = replace(anchor_configuration(), jets=JetArray(int(count), *inputs[:2]))
    jet_count, *values = astuple(array_state(device, ArrayInputs(*inputs[2:])))
    assert jet_count == count
    return tuple(values)


FLOOR: dict[str, Callable[..., tuple[Output, ...]]] = {
    "array": _array,
    "stagnation": lambda *inputs: astuple(stagnation_state(*inputs)),
}
LINES = [
    line
    for line in (ROOT / TABLE).read_text(encoding="utf-8").splitlines()
    if not line.startswith("#")
]
STEPS = [line for line in LINES if line.startswith("steps_between ")]


def steps_between(one: float, other: float) -> int:
    """Count the binary64 values from one number to the other; both zeros are one."""

    def place(value: float) -> int:
        bits: int = struct.unpack("<q", struct.pack("<d", value))[0]
        return bits if bits >= 0 else -(bits + 2**63)

    return abs(place(one) - place(other))


@pytest.mark.parametrize("line", STEPS)
def test_the_distance_is_the_number_of_steps(line: str) -> None:
    """The table holds how many steps lie between two numbers."""
    left, steps = line.split(" = ")
    _, one, other = left.split(" ")
    assert steps_between(float(one), float(other)) == int(steps)
    assert steps_between(float(other), float(one)) == int(steps)


@pytest.mark.parametrize("line", [line for line in LINES if line not in STEPS])
def test_the_floor_meets_the_published_equation(line: str) -> None:
    """Every output lies within sixteen steps of binary64 from the table."""
    left, right = line.split(" = ")
    function, *inputs = left.split(" ")
    outputs = FLOOR[function](*(float(one) for one in inputs))
    expected = right.split(" ")
    assert len(outputs) == len(expected)
    for output, word in zip(outputs, expected, strict=True):
        assert steps_between(output, float(word)) <= LARGEST_DISTANCE


def test_every_limit_excludes_its_own_value() -> None:
    """A ratio of one compresses nothing, and a jet is smaller than its sphere."""
    above = math.nextafter(1.0, 2.0)
    assert require_convergence_ratio(above) == above
    with pytest.raises(DeviceConfigurationError, match="convergence_ratio"):
        require_convergence_ratio(1.0)
    assert adiabatic_temperature_gain(2.0, above) > 1.0
    with pytest.raises(DeviceConfigurationError, match="adiabatic_index"):
        adiabatic_temperature_gain(2.0, 1.0)
    assert jet_half_angle_rad(math.nextafter(1.0, 0.0), 1.0) < math.pi / 2
    with pytest.raises(DeviceConfigurationError, match="jet_radius_m"):
        jet_half_angle_rad(1.0, 1.0)


def test_a_caller_with_few_digits_gets_the_same_table() -> None:
    """The tool counts with its own sixty digits, from its first line on."""
    with localcontext(prec=9):
        again = runpy.run_path(str(ROOT / "tools/make_physics_reference.py"))
        assert again["table"]() == table()


def test_the_table_is_the_one_of_the_equations(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The tracked table is current; a changed or missing one is refused."""
    assert float(PI) == math.pi
    assert len(LINES) == len(CASES) + len(DISTANCES)
    assert len(STEPS) == len(DISTANCES)
    assert main(["--check", "--root", str(ROOT)]) == 0
    (tmp_path / TABLE).parent.mkdir(parents=True)
    assert main(["--check", "--root", str(tmp_path)]) == 1
    assert "write it again" in capsys.readouterr().err
    assert main(["--root", str(tmp_path)]) == 0
    assert (tmp_path / TABLE).read_text(encoding="utf-8") == table()
    (tmp_path / TABLE).write_text(table().replace("= 1", "= 2"), encoding="utf-8")
    assert main(["--check", "--root", str(tmp_path)]) == 1
