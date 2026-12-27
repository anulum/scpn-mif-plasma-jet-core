<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN MIF Plasma Jet Core — tutorial: an array of plasma jets
-->

# Tutorial: an array of plasma jets from declaration to record

This page follows one synthetic design through the package: a validated
configuration, the array of jets that converges on a centre, the ideal compression
that follows, and the complete level-0 record with its digest. The numbers describe
no real machine. Every example runs in the test suite, so the output shown is the
output of the code.

## Declare the configuration

A configuration names its device class, the jets, and the registry version that the
class identifier comes from.

```pycon
>>> from scpn_mif_plasma_jet_core import (
...     DeviceConfiguration,
...     JetArray,
...     RegistryBinding,
... )
>>> registry = RegistryBinding(
...     version="1.0.0",
...     digest_sha256="786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090",
... )
>>> configuration = DeviceConfiguration(
...     identifier="plasma_jet_mif",
...     jets=JetArray(jet_count=36, jet_mass_mg=2.0, jet_velocity_km_s=50.0),
...     registry=registry,
... )
>>> print(f"{configuration.jets.total_kinetic_energy_kj():.1f} kJ in the array")
90.0 kJ in the array
>>> configuration.consistency_report()
()

```

One jet cannot converge with itself, so an array needs at least two:

```pycon
>>> JetArray(jet_count=1, jet_mass_mg=2.0, jet_velocity_km_s=50.0)
Traceback (most recent call last):
    ...
scpn_mif_plasma_jet_core.errors.DeviceConfigurationError: jet_count: must be at least 2, got 1

```

A small array is accepted and reported:

```pycon
>>> from dataclasses import replace
>>> small = replace(configuration, jets=replace(configuration.jets, jet_count=12))
>>> for finding in small.consistency_report():
...     print(f"{finding.field}: {finding.message}")
jets.jet_count: jet count 12 is below the declared spherically convergent array size 30

```

## The array

The radius of a jet and the radius of the sphere it starts from are declared inputs.
They decide how much of the sphere the jets cover and how dense a shell of them is:

```pycon
>>> from scpn_mif_plasma_jet_core import ArrayInputs, array_state
>>> inputs = ArrayInputs(jet_radius_m=0.05, launch_radius_m=0.6)
>>> state = array_state(configuration, inputs)
>>> print(f"{state.solid_angle_coverage:.1%} of the sphere")
6.3% of the sphere
>>> print(f"{state.shell_mass_density_kg_m3:.2e} kg/m3 in the shell")
1.59e-04 kg/m3 in the shell
>>> print(f"{state.ram_pressure_pa / 1e6:.3f} MPa ram pressure")
0.398 MPa ram pressure

```

The covered part is a sum of cap areas. It says nothing about a gap between two
jets, and the merging of the jets is not modelled.

## The compression

A spherical compression by a declared ratio raises the density with its third power.
The temperature follows from the adiabatic law, without any loss:

```pycon
>>> from scpn_mif_plasma_jet_core import level0_physics
>>> record = level0_physics(configuration, inputs, convergence_ratio=10.0)
>>> stagnation = record.stagnation
>>> print(f"radius {stagnation.stagnation_radius_m * 1e3:.0f} mm")
radius 60 mm
>>> print(f"density x{stagnation.density_gain:.0f}")
density x1000
>>> print(f"temperature x{stagnation.temperature_gain:.0f}")
temperature x100

```

Both gains are upper bounds of an ideal process, not predictions.

## The complete level-0 record

The record is serialised canonically. Its digest identifies the configuration, the
inputs and every result together, and the statements on what the record does not
claim are part of it.

```pycon
>>> record.digest_sha256()
'cbbcfd0cf5eca285ee9ea7285153a2d188bd045b95f7d379803f949d15198335'
>>> record.to_record()["non_claims"][3]
'the compressed density and temperature are the loss-free limits; both are upper bounds, never predictions'

```

## Where to go next

- [Architecture](../ARCHITECTURE.md) places the package among its neighbours.
- [ADR 0005](../adr/0005-level0-device-physics.md) names the source of each closed
  form.
- [Benchmarks](../benchmarks.md) say how the timings are measured.
