# ADC12 HPDC UMAT research prototype

This repository develops a staged, learning-oriented Abaqus/Standard UMAT for
microstructure- and porosity-informed modeling of HPDC ADC12 aluminum alloy.
The current implementation is **Stage 1 only: small-strain isotropic linear
elasticity**.

No Mori-Tanaka homogenization, GTN model, Weibull cracking, Eshelby tensor, or
damage model is implemented at this stage.

## Units and example properties

All Stage 1 files use the consistent `mm-N-MPa` unit system. The verification
model uses the following **example values**, not calibrated ADC12 properties:

| Property | Example value | Unit | Status |
|---|---:|---|---|
| Young's modulus, `E` | 70000 | MPa | example value; calibration required |
| Poisson's ratio, `nu` | 0.3 | - | example value; calibration required |

Do not treat these values as a production material card.

## Repository layout

```text
docs/verification/       Stage-specific verification notes
scripts/                 General helper scripts
src/stage1_elastic/      Stage 1 UMAT source
tests/abaqus_inp/stage1/ Built-in and UMAT single-element tests
tests/expected/           Expected-result notes
```

The original project requirements remain in `PROJECT_CONTEXT.md`,
`PRODUCT_SPEC.md`, `TECH_SPEC.md`, and `IMPLEMENTATION_PLAN.md`.

## Stage 1 constitutive model

The UMAT computes the three-dimensional isotropic elastic stiffness from
`PROPS(1)=E` and `PROPS(2)=nu`, then performs the incremental update

```text
stress_new = stress_old + DDSDDE * strain_increment
```

Abaqus supplies engineering shear strains to UMAT. Therefore the shear
diagonal entries `DDSDDE(4,4)`, `DDSDDE(5,5)`, and `DDSDDE(6,6)` are `MU`,
not `2*MU`.

## Prerequisites

- Windows 10
- Abaqus/Standard 2022
- A Visual Studio and Intel Fortran/oneAPI combination supported by the local
  Abaqus installation
- An initialized Abaqus Command environment

Check the user-subroutine toolchain first:

```bat
abaqus verify -user_std
```

## Run Stage 1

Open Abaqus Command and change to the Stage 1 test directory:

```bat
cd /d <repository>\tests\abaqus_inp\stage1
run_stage1.bat
```

The batch file runs the built-in `*Elastic` model, runs the equivalent UMAT
model, and invokes `compare_stage1.py` through Abaqus Python.

Equivalent manual commands are:

```bat
abaqus job=single_elastic_builtin input=single_elastic_builtin.inp interactive
abaqus job=single_elastic_umat input=single_elastic_umat.inp user=../../../src/stage1_elastic/umat_elastic_v1.for interactive
abaqus python compare_stage1.py
```

Existing job files with the same names should be removed before rerunning.
The helper `scripts\cleanup_abaqus_outputs.bat` removes generated Abaqus files
only from the current directory.

## Verification result and pass criteria

Both models use one 1 mm cube C3D8 element and prescribe `U1=0.001 mm` on the
`x=1 mm` face. For the example elastic constants, the expected nominal values
are approximately `E11=0.001`, `S11=70 MPa`, and total loaded-face reaction
force magnitude `70 N`.

The comparison script reads the final frame of both ODB files and compares
volume-averaged `S11`, `S22`, `S33`, and the summed loaded-face `RF1`. Stage 1
passes when every comparison satisfies

```text
absolute difference <= 1.0e-6 + 1.0e-6 * max(abs(built-in), abs(UMAT))
```

The comparison with Abaqus built-in elasticity is authoritative; nominal hand
calculations are supporting checks only. See
`docs/verification/stage1_elastic.md` for the complete checklist and common
failures.

## Data and confidentiality

Do not commit company geometry, customer identifiers, private process
conditions, raw internal tests, non-public CT/RT data, or proprietary material
cards. Use public, synthetic, anonymized, or normalized inputs. Mark uncertain
parameters as `assumption`, `example value`, `calibration required`,
`literature check required`, or `future work`.

## Current status

The Stage 1 source and verification structure are present. Abaqus execution
must be performed in a configured Abaqus 2022 environment before Stage 1 can
be declared solver-verified. Stage 2 must not begin until both jobs complete
and all comparison checks pass.

