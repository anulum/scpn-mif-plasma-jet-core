# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN MIF Plasma Jet Core — reference values of the level-0 physics from the equations

"""Write the reference values that the level-0 physics must meet.

Every value comes from the published equation, evaluated here a second time with
sixty decimal digits. Nothing of the package is imported, so an error in a
formula of the package does not reach the table. An input is the exact double
that the package receives, so the only difference left between the package and
the table is the rounding of the package itself.

Usage: ``make_physics_reference.py [--check]``. Without the option the table is
written; with it the command fails when the tracked table differs.
"""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Callable
from decimal import Context, Decimal, localcontext
from pathlib import Path
from typing import Final

TABLE: Final = Path("tests/data/physics_reference.txt")
DIGITS: Final = Context(prec=60)
HEADER: Final = """\
# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN MIF Plasma Jet Core — reference values of the level-0 physics
#
# Written by tools/make_physics_reference.py from the published equations with
# sixty decimal digits. One line holds: function, inputs, =, outputs.
# The lines of steps_between hold two numbers and how many binary64 values lie
# from one to the other; the reader checks its measure of distance on them.
"""

PI: Final = Decimal("3.14159265358979323846264338327950288419716939937510582097494459")


type Value = Decimal


def _arcsine(x: Decimal) -> Decimal:
    """Return the angle of a sine below one half from its power series."""
    term = total = x
    order = 1
    while abs(term) > Decimal("1e-55"):
        term *= x**2 * order / (order + 1)
        order += 2
        total += term / order
    return total


def array(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the state of the array before the jets meet.

    Parameters
    ----------
    *inputs
        In this order:

        1. count of the jets;
        2. mass of one jet in milligrams;
        3. its speed in kilometres per second;
        4. radius of one jet in metres;
        5. radius of the sphere from which the jets start in metres.

    Returns
    -------
    tuple[Value, ...]
        The members of the array state after the count, in the order of their
        class.
    """
    count, mass, speed, jet, launch = inputs
    # Milligrams times squares of kilometres per second are joules.
    energy = mass * speed**2 / 2
    volume = 4 * PI * launch**2 * (2 * jet)
    density = count * mass / 1_000_000 / volume
    sine = jet / launch
    # A cap of half angle a covers (1 - cos a) / 2 of the sphere.
    cap = (1 - (1 - sine**2).sqrt()) / 2
    return (
        mass / 1_000_000,
        count * mass / 1_000_000,
        1000 * speed,
        energy,
        count * energy,
        _arcsine(sine),
        count * cap,
        density,
        density * (1000 * speed) ** 2,
    )


def stagnation(
    radius: Decimal, density: Decimal, convergence: Decimal, index: Decimal
) -> tuple[Value, ...]:
    """Return the ideal compression of the closed sphere.

    Parameters
    ----------
    radius
        Radius before the compression in metres.
    density
        Mass density before the compression in kilograms per cubic metre.
    convergence
        Factor by which the radius falls.
    index
        Adiabatic index of the plasma.

    Returns
    -------
    tuple[Value, ...]
        The members of the stagnation state in the order of their class.
    """
    # The mass in the sphere stays, and T V^(gamma - 1) is constant.
    volume = convergence**3
    heating = volume ** (index - 1)
    return (
        convergence,
        radius,
        radius / convergence,
        index,
        volume,
        heating,
        density * volume,
    )


CASES: Final[tuple[tuple[Callable[..., tuple[Value, ...]], tuple[float, ...]], ...]] = (
    (array, (36.0, 2.3, 53.0, 0.0475, 1.13)),
    (array, (7.0, 8.9, 37.0, 0.31, 0.83)),
    (stagnation, (1.13, 0.0091, 11.3, 5.0 / 3.0)),
    (stagnation, (0.83, 0.47, 1.7, 1.37)),
)


DISTANCES: Final = (
    (1.0, math.inf, 0),
    (3.5, math.inf, 16),
    (3.5, math.inf, 17),
    (3.5, -math.inf, 16),
    (-3.5, math.inf, 17),
    (2.0, -math.inf, 16),
    (float.fromhex("0x1.7ffffffffffffp+0"), math.inf, 24),
    (1e-323, -math.inf, 5),
)
"""Start, direction and number of steps, also over a power of two and over zero."""


def table() -> str:
    """Return the text of the reference table.

    Returns
    -------
    str
        Header, one line for each case and one for each distance.
    """
    lines = [HEADER]
    with localcontext(DIGITS):
        for function, inputs in CASES:
            outputs = function(*(Decimal(one) for one in inputs))
            row = [function.__name__, *(repr(one) for one in inputs), "="]
            lines.append(
                " ".join([*row, *(repr(float(one)) for one in outputs)]) + "\n"
            )
    for start, direction, steps in DISTANCES:
        end = math.nextafter(start, direction, steps=steps)
        lines.append(f"steps_between {start!r} {end!r} = {steps}\n")
    return "".join(lines)


def main(arguments: list[str] | None = None) -> int:
    """Write the table, or compare it with the tracked one.

    Parameters
    ----------
    arguments
        Command line without the program name; the process arguments by default.

    Returns
    -------
    int
        Zero on success, one when the tracked table differs.
    """
    parser = argparse.ArgumentParser(description="reference values of the physics")
    parser.add_argument("--check", action="store_true", help="only compare")
    parser.add_argument("--root", type=Path, default=Path(), help="repository root")
    options = parser.parse_args(arguments)
    path = options.root / TABLE
    text = table()
    if not options.check:
        path.write_text(text, encoding="utf-8")
        sys.stdout.write(f"wrote {TABLE}\n")
        return 0
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        sys.stdout.write(f"{TABLE} is current\n")
        return 0
    sys.stderr.write(f"{TABLE} differs from the equations, write it again\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
