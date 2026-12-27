<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN MIF Plasma Jet Core — VALIDATION
-->

# Validation

Every gate currently active in this repository, with its exact scope,
followed by the evidence record of each implemented capability.

## Local gates

| Gate | Command | Scope |
| --- | --- | --- |
| Lint | `ruff check .` | all Python under `src/`, `tools/`, `tests/` and `benchmarks/` |
| Format | `ruff format --check .` | same scope |
| Docstrings | `pydoclint src tools fuzz tests benchmarks conftest.py` | every documented parameter agrees with its signature |
| Security rules | `bandit -q -c pyproject.toml -r src tools benchmarks` | every rule except the two that report each use of `subprocess` with a fixed argument vector |
| Import contracts | `lint-imports --no-cache --no-logo` | layers of the package, of its physics and of its observability; no direct import of a CAD back-end or of a neighbouring repository |
| Declared dependencies | `deptry src` | every import is declared and every declared dependency is used |
| Typing | `mypy --strict src tools fuzz tests benchmarks conftest.py` | zero errors, strict mode |
| Second type checker | `basedpyright` | zero errors on the same files |
| Tests + coverage | `pytest -q --cov=src --cov=tools --cov-branch --cov-fail-under=100` | 100 % statement and branch coverage of `src/` and `tools/`, in random order, with warnings as errors; the examples of the docstrings and of `docs/tutorials/` run with them |
| Runtime types | `pytest -q --typeguard-packages=scpn_mif_plasma_jet_core --typeguard-collection-check-strategy=ALL_ITEMS` | every annotation of the package holds in the tests |
| Domain manifest | `python3 tools/validate_reactor_domain.py reactor-domain.json` | schema, the project, configurations and registry release of this repository, capability inventory shape and ceiling rule, safety boundary |
| Studio descriptor | `python3 tools/derive_studio_descriptor.py --check` | committed descriptor byte-identical to a fresh derivation |
| Capability inventory | `python3 tools/generate_capability_inventory.py --check` | committed inventory byte-identical to a fresh generation |
| Public API | `python3 tools/check_api_changes.py` | no removed name, moved, removed or newly required parameter or changed default against `origin/main` (in CI the commit before the change) unless a `changed` or `removed` fragment names it |
| Licensing | `reuse lint` | REUSE 3.x compliance of the full tree |
| Workflow lint | `actionlint` | all files under `.github/workflows/` |
| Workflow modularity | `python3 tools/audit_workflows.py` | distributed workflow inventory: single ownership per job, coordinator/gate contract, action pinning, size ceilings |
| Documentation | `python3 tools/preflight.py --only docs` | UTF-8 readability and relative-link integrity of every Markdown file git would publish |
| Documentation site | `mkdocs build --strict --clean` | every page of `docs/` builds without a warning |
| Site links | `lychee --offline --include-fragments` | every internal link and anchor of the built site |
| Change fragments | `towncrier build --draft --version check` | every fragment in `changelog.d/` renders |
| Orchestrated | `python3 tools/preflight.py` | fail-closed run of all gates above |

`make accessibility` checks every built page against WCAG 2.2 AA with axe. It
needs Node.js and Chrome and is not part of the preflight; `docs.yml` runs it.
| Installed wheel (CI only) | `python -I tools/installed_package_check.py --checkout <checkout>` in a clean environment holding the built wheel and the hash-locked kernel library | package imported from site-packages, `py.typed` shipped, metadata version and the kernel requirement, configuration round trip, deterministic level-0 record of the anchor, plan/envelope round trip and envelope verification through the installed parsers |

### Dead-code review

`make dead-code` and the static-analysis workflow print the report of vulture
over `src/`, `tools/` and `benchmarks/`. It is read by a person: a finding is
wired, or kept with its reason, and nothing is removed automatically. The
review of 2026-12-27 decided on these findings:

| Finding | Decision |
| --- | --- |
| `DeviceConfiguration.consistency_report`, `DiagnosticPlan.consistency_report` | kept: public methods for the caller (ADR 0002), covered by the tests |
| `FrameKind.MACHINE_CARTESIAN`, `SignalRole.AUXILIARY` | kept: values a declared plan may carry, read from a record by value |

### Registry release of the domain manifest

`reactor-domain.json` names one release of the reactor registry of SCPN Phase
Orchestrator (SPO) by version and digest. Which release and which
configurations belong to this repository is fixed by review, as constants in
`tools/validate_reactor_domain.py`. The manifest, the release record and, with
`--map`, the portfolio map have to agree with these constants; none of them
can select another release. The check needs no network, no map and no installed
registry package, and it finds the record beside the tool, whatever folder it
is started from.

The record is `tools/data/spo-registry-release.json`:

| Property | Value |
| --- | --- |
| Release | `1.0.0`, SHA-256 `786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090` over the bytes of the file |
| Content | the canonical registry record: 32 configurations, and four aliases, which are not configuration identifiers |
| Origin | <https://github.com/anulum/scpn-phase-orchestrator>, `src/scpn_phase_orchestrator/reactor_semantics/registry.py` at commit `e43be147c6c6210f10d27e38ffb9f7bb92a44178` |
| Licence | AGPL-3.0-or-later, same owner as this repository; ownership record beside the file |

The file is one line without a final newline, as the registry encodes the
record that it digests; hooks and editors leave its end alone.

| Finding | Meaning |
| --- | --- |
| `registry record:` | the record is absent, unreadable or has other bytes |
| `spo_registry: unrecognised pair` | version and digest together are no published release |
| `spo_registry: wrong receiver` | a published release that this repository does not use |
| `spo_registry.source_path:` | not the path of the registry in its repository |
| `project:`, `configurations:` | another project, or not exactly the assigned configurations in order; a name that the release does not contain is reported as well |
| `map:` | the portfolio map is absent, malformed or disagrees with the constants |

A new release is taken over in one reviewed change, after the owners of the
registry and of the portfolio map have agreed to it:

1. With the registry package importable, write the record from its public
   lookup:

   ```python
   import hashlib
   import json
   from pathlib import Path

   from scpn_phase_orchestrator.reactor_semantics import (
       resolve_reactor_registry_release,
   )

   version = "1.0.0"
   digest = "786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090"
   release = resolve_reactor_registry_release(version, digest)
   record = json.dumps(
       release.to_record(),
       ensure_ascii=False,
       allow_nan=False,
       sort_keys=True,
       separators=(",", ":"),
   ).encode("utf-8")
   assert hashlib.sha256(record).hexdigest() == digest
   Path("tools/data/spo-registry-release.json").write_bytes(record)
   ```

2. Change the constants of the validator, the values in
   `tests/test_registry_release.py` and the pair in `reactor-domain.json`.
3. Renew what carries the digest of the manifest: the Studio descriptor and
   the capability inventory with `--write`, and the recorded plan envelopes.
4. Change every other place that names the release. `git grep` with the old
   digest finds them in the code, its tests and examples and the documents,
   this table included.

## Workflow gates

The workflows run on GitHub with every push to `main` and with every pull
request; the audits and the dependency canary also run on a schedule.

The hosted surface is modular: `ci.yml` is a coordinator that carries
only trigger policy, two reusable-workflow calls, and one stable
fail-closed `gate` job aggregating every category (failure,
cancellation, and unexpected skips all fail the gate). Every job is
declared and owned exactly once in the versioned inventory
`.github/workflow-inventory.json`, which the workflow-modularity guard
verifies locally and in hosted CI.

| Workflow | Purpose |
| --- | --- |
| `ci.yml` | coordinator and stable required gate |
| `reusable-static-policy.yml` | lint, format, typing, domain policy, workflow guard |
| `reusable-tests.yml` | tests with complete statement and branch coverage |
| `compatibility.yml` | tests on Linux ARM64 and on the coming CPython |
| `canary.yml` | weekly tests with the dependencies resolved to their lowest and newest versions |
| `mutation.yml` | every changed operation, limit and message of the level-0 physics makes a test fail |
| `fuzz.yml` | changed documents fed to the three public parsers for a minute, and for half an hour every week |
| `pre-commit.yml` | exact pre-commit parity |
| `codeql.yml` | Python code scanning |
| `security-audit.yml` | secrets, dependency, licence, and workflow policy |
| `docs.yml` | documentation site, links, accessibility and change fragments, no deployment |
| `sbom.yml` | reproducible dependency inventory, no release |
| `scorecard.yml` | read-only supply-chain analysis |
| `dependency-review.yml` | dependency changes of pull requests |

## Device configuration model

Evidence record of the `device_configuration_model` capability
(`computational_prototype`; design record: `docs/adr/0002-device-configuration-model.md`).

What is exercised, all under the 100 % statement-and-branch coverage gate:

- Validated frozen parameter objects (`JetArray`,
  `DeviceConfiguration`) rejecting non-finite values, non-positive
  extents, and a single-jet declaration (a converging liner needs
  multiple jets) — every rejection branch is tested.
- The standard-mechanics kinetic-energy relations (per jet and total)
  as documented derived quantities, with an advisory finding for arrays
  below the declared spherically convergent size of 30 jets (the jet
  count of the PLX design in the filed related arXiv:1201.1879, Fig. 1,
  PDF p. 3; the preprint prints no minimum, and the earlier claim that a
  liner is not formed below 30 was removed on 2026-10-31), reported and
  never clamped.
- Canonical serialisation (sorted keys, NaN/infinity rejected on both
  emit and parse), SHA-256 digest identity, and a strict round-trip
  parser that refuses unknown fields.
- A data-only pin equality check binding the model to the SPO reactor
  registry version and digest declared in `reactor-domain.json`.

Bounded claims — what is NOT claimed:

- No parameter set describes, approximates, or validates any real
  machine; every exercised parameter set is a synthetic test fixture.
- The estimates are advisory regime checks, not merging, compression,
  or yield results; no benchmark, dataset, solver, controller, or
  experimental correlation exists in this repository.

## Diagnostic and clock semantics

Evidence record of the `diagnostic_clock_semantics` capability
(`computational_prototype`; design record: `docs/adr/0003-diagnostic-clock-semantics.md`).

What is exercised, all under the 100 % statement-and-branch coverage gate:

- Validated frozen declaration objects (`ClockModel`,
  `DiagnosticChannelPlan`, `DeferredCandidate`, `DiagnosticPlan`)
  rejecting catalogue misalignment: inapplicable candidates,
  inadmissible carriers, evidence-vocabulary mismatches, incompatible
  clock kinds, Nyquist violations, unresolvable event-timing bounds,
  and incomplete candidate coverage — every rejection branch is tested.
- A data-only pin (`ObservabilityBinding`) to the SPO
  observability-profile catalogue release `1.0.0`
  (`d70c0de696534e5a77066ef8420cf7ca17bc4d7321984b0ac83523dbc1dce609`),
  bound in turn to reactor registry `1.0.0`; a plan pinned to any other
  release is rejected.
- A reference plan mirroring canonical practice with synthetic
  declarations: jet-arrival train, convergence trajectory, merge-asymmetry set, synthetic oscillator, each bound to its clock domain.
- Documented advisory band and timing checks with their sources stated
  in the code: the declared merge-asymmetry design band 10 kHz–100 MHz and sub-µs jet-arrival design bound — synthetic bounds; the filed related preprint (arXiv:1201.1879) describes µs-scale implosion and pressure times (PDF pp. 12–16) but prints neither band; findings are reported, never clamped.
- Canonical serialisation (sorted keys, NaN/infinity rejected on both
  emit and parse), SHA-256 digest identity, and a strict round-trip
  parser that refuses unknown fields.

Bounded claims — what is NOT claimed:

- No channel describes a real diagnostic, measurement, or facility;
  every plan is a synthetic declaration of HOW evidence slots would be
  bound, marked `synthetic=True` by hard invariant.
- No SPO semantic-profile ingress is declared; the profile registry
  `ingress_state` for this device family remains `not_declared`, and
  no adapter, producer, or handoff exists in this repository.

### Portable plan envelope

The `diagnostic_clock_semantics` capability additionally exercises a
producer-owned portable envelope
(`src/scpn_mif_plasma_jet_core/plan_envelope.py`,
`scpn.reactor-diagnostic-plan-envelope.v1` version `1.0.0`): one
canonically serialised object carrying the exact project identity and
owned configurations, the capability and its maturity, the
synthetic/review-only/non-actuating statements, both SPO registry pins,
the SHA-256 digest of the inner canonical plan, the producer revision,
and fixed no-observation/no-control non-claims. The committed immutable
fixture (`tests/data/plan_envelope_fixture.json`, byte hash pinned in
the tests) is verified together with positive, tamper, wrong-project,
wrong-configuration, registry-drift, duplicate-member, and non-finite
rejection paths, all under the 100 % coverage gate. The envelope claims
nothing beyond the enveloped synthetic declaration.

### Typed frames, clock relations, and acquisition geometry

The deepened model adds typed reference frames (per-repository allowed
`FrameKind` subset; every noncyclic `coordinate_frame` binding must
reference a declared frame), clock synchronisation relations
(synthetic offset/uncertainty BOUNDS between declared non-simulation
clocks with an explicit method statement — no correlation evidence is
claimed and no clock is mapped to physical wall time), and per-channel
acquisition windows and element counts with device-cited advisory
scales. Both decoders are hardened per the SPO intake architecture:
recursive exact-key refusal in every nested entry, duplicate-member
refusal, and byte-canonical refusal (a document that is not exactly
canonical bytes is rejected). The envelope is `1.1.0`, adding
`manifest_sha256` — the SHA-256 of the committed canonical
`reactor-domain.json` — verified in tests against the committed file.
All declarations remain synthetic; nothing here observes or controls
anything.

### Signal inventories, frame transformations, and clock topology

The depth slice (envelope `1.2.0`; a `1.1.0` document is refused by the
`1.2.0` codec and vice versa — no defaults, no cross-version coercion;
`1.1.0` remains historical custody at the consumer) adds three typed
declaration surfaces, every branch under the 100 % statement-and-branch
gate:

- A per-channel **signal inventory** (`SignalDeclaration`: identifier,
  quantity, unit, role, description). Hard rules: non-empty, unique and
  sorted; exactly one `carrier`; a `timing_marker` in `"s"` exactly for
  event-relative channels and forbidden otherwise; numerical-only
  channels declare a single `phase`/`rad` carrier. Quantity and unit are
  declared tokens — no SI or UCUM validation is performed or claimed —
  and no declaration creates or overrides a candidate, carrier,
  observation, or phase: the candidate profile stays authoritative. An
  advisory flags a multi-element cyclic array without an amplitude
  signal.
- **Frame transformations** (`FrameTransformation`): the frame kinds this
  repository may declare admit no transformation pair, so the
  transformation tuple must be empty and a second frame — which could
  never be connected — is refused. The model, its admissibility table
  and its declaration-only semantics (`evidence_claimed` always `False`)
  are shared with the portfolio.
- A **clock topology** (`ClockDomain`, `ClockTopology`): every physical
  clock in exactly one domain, the simulation clock in none; a domain
  holding a facility clock is rooted there, otherwise at its shot-event
  epoch; every non-root member declares a relation to its root; every
  non-reference root declares a relation to the reference root (star);
  relations must not form a cycle. The reference plan declares one
  domain (`clk_facility` root, `clk_shot` member); multi-domain rules
  are exercised by test-constructed plans. Scopes are declarations;
  `mapping_state` stays `unmapped`.

## Level-0 device physics

Evidence record of the `level0_device_physics` capability
(`computational_prototype`; design record: `docs/adr/0005-level0-device-physics.md`).

What is exercised, all under the 100 % statement-and-branch coverage gate:

- **The array as a forming liner.** Its mass and kinetic energy in SI; the
  half-angle one jet subtends at the centre; the fraction of the sphere
  the caps add up to, checked monotone in both the count and the jet
  radius; the shell density of the liner the jets are meant to form; and
  its ram pressure.
- **A spherical convergence, not a cylindrical one.** The density gain is
  the volume ratio `(r_0/r)^3` and the temperature gain
  `(r_0/r)^(3(gamma-1))`. At `gamma = 5/3` that exponent is **exactly
  2.0** in binary, which was measured: the cylindrical families'
  `2(gamma-1)` is 1.3333333333333335 and is not exactly four thirds, so
  the equality is written here and could not be written there. The
  non-integer power goes through the shared library's deterministic
  kernel.
- Every refusal branch: a jet radius that does not fit on its launch
  sphere; a count below one, including a boolean; a radius, density or
  speed that is zero, negative, infinite or not-a-number; a convergence
  ratio that does not converge, checked on both relations; and an
  adiabatic index that would not heat.
- Canonical serialisation, digest identity and stability, digest movement
  when the convergence moves, and the two halves of the record agreeing on
  where the implosion starts.
- **Reference values**: `tools/make_physics_reference.py` evaluates the
  equations a second time with sixty decimal digits and imports nothing of
  the package. `tests/test_physics_reference.py` reads the table and
  allows sixteen units in the last place. Mutation tests change every
  operation of the Python formulas; `mutation.yml` fails when a change
  passes the tests. Changes that behave like the original are listed with
  their reason in
  [`tests/equivalent_mutants.txt`](tests/equivalent_mutants.txt).

Anchoring — three printed numbers that check one another:

- **Printed** by Hsu et al. (arXiv:1201.1879, the filed related preprint):
  30 jets (Fig. 1, PDF p. 3), 50 km/s and a jet radius of 5 cm (PDF p. 2),
  a total liner mass of 300 mg, a total kinetic energy of 376 kJ and an
  initial mass density of 6.63e-4 kg/m^3 (PDF p. 9), and a vacuum chamber
  3 m across (PDF p. 4). Page numbers are those of the filed PDF.
- The **per-jet mass is derived** and exact: 300 mg over 30 jets is 10 mg.
- The **energy checks the mass and the speed**: half the printed mass
  times the printed speed squared is 375.0 kJ against the printed 376 kJ.
  Asserted at half a per cent, not as an equality, because the source
  rounds its energy to three figures. Measured agreement 0.27 %.
- The **density pins the one declared value**. The source prints no launch
  radius. The radius at which the printed mass over a shell one printed
  jet diameter thick gives the printed density is 0.60 m, inside the
  printed chamber; the fixture declares that and a test asserts the
  density comes back to better than a tenth of a per cent.
- **The printed array does not cover the sphere** — about five per cent —
  and a test asserts it, which is why the filed source is a study of
  whether the jets merge rather than an assertion that they do.

Bounded claims — what is NOT claimed:

- **The merging of discrete jets into a liner is not modelled.** The solid
  angle reported is a sum of cap areas, not a coverage map: caps cannot
  tile a sphere, so a value above one means they overlap somewhere and
  says nothing about whether any point is left bare.
- The compressed density and temperature are the loss-free limits; both
  are upper bounds, never predictions.
- No equation of motion, equation of state or transport equation is
  solved; no yield, gain, confinement or breakeven statement is made; and
  no value describes or validates a real machine.
