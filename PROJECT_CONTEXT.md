# PROJECT_CONTEXT

## Project name

ADC12 HPDC microstructure- and porosity-informed UMAT for Abaqus/Standard.

## Research background

The user is a company-sponsored graduate researcher working on High Pressure Die Casting (HPDC) ADC12 aluminum alloy components. The research objective is to model how porosity, discontinuities, and microstructural features affect mechanical response, ductile damage, fracture scatter, and structural finite element analysis results.

The final deliverable is not a simple grade-dependent material-property table. The intended contribution is a constitutive-modeling workflow that maps inspection and microstructure information into Abaqus/Standard-compatible material parameters.

Target mapping:

```text
ASTM E505 grade or RT/CT porosity descriptor
+ microstructure statistics
+ tensile/fracture tests
+ literature-calibrated parameters
-> constitutive model parameter set
-> Abaqus/Standard UMAT
-> structural simulation response
```

## User skill level and collaboration mode

The user can use Abaqus at a basic level, but is a beginner in:

- Abaqus UMAT
- Fortran
- tensor notation
- continuum mechanics
- plasticity
- ductile damage mechanics
- micromechanics
- Mori-Tanaka homogenization
- Eshelby tensor implementation

Therefore, the codebase must be written as a learning-oriented research code, not as a black-box production code. All code should be clear, modular, heavily commented, and staged.

## Security and ethics constraints

The user is sponsored by a company. The repository must avoid exposing confidential information.

Do not hard-code or include:

- company internal geometry
- customer names
- private process conditions
- raw internal test data
- confidential acceptance criteria
- non-public material cards
- non-public CT/RT datasets

Allowed information forms:

- anonymized data
- normalized data
- synthetic test inputs
- public literature parameters
- range-based parameter examples
- grade labels without proprietary definitions
- placeholder calibration tables

When information is uncertain, mark it explicitly as one of:

- `assumption`
- `to be confirmed`
- `literature check required`
- `calibration required`
- `future work`

Do not invent papers, equations, standards, or numerical values.

## Reference model used as conceptual background

A key uploaded reference is a doctoral thesis on multi-scale finite element modeling with mean-field homogenization for cast aluminum alloy. The thesis models cast aluminum alloy using:

- Al matrix
- Si particles
- voids
- Mori-Tanaka mean-field homogenization
- modified GTN ductile damage in the Al matrix
- Weibull probabilistic cracking of Si particles
- Abaqus/Standard UMAT implementation

Important ideas from the reference thesis:

- Cast Al alloys are treated as microstructure-based materials rather than purely empirical stress-strain materials.
- Si particles are treated as elastic brittle inclusions.
- Microvoids are treated as part of the Al matrix damage state.
- Si particle cracking contributes to void nucleation.
- Macrovoids strongly influence fracture scatter.
- Abaqus/Standard UMAT is used for implicit FE simulation.
- The final homogenized stress and Jacobian are returned to Abaqus.

This repository must not copy thesis text, code, or proprietary implementation. It may use the thesis as a conceptual and scientific reference only.

## Difference between prior model and this project

The user's target model differs from the uploaded reference thesis in several ways.

| Item | Prior reference model | This project |
|---|---|---|
| Alloy | A365.0-T6 cast Al alloy | HPDC ADC12 aluminum alloy |
| Phase model | primarily Al matrix + Si particles + voids | Al matrix + eutectic Si + IMC + porosity/damage |
| Inclusion shape | spherical Si particles | ellipsoidal Si/IMC candidates |
| Eshelby tensor | spherical assumption | spherical first, then oblate/prolate ellipsoid |
| IMC treatment | observed but not primary modeled phase | explicit third phase candidate |
| Porosity descriptor | microvoid/macrovoid statistics | ASTM E505 or RT/CT grade-to-parameter mapping |
| Industrial output | microstructure fracture prediction | quality-grade-to-structural-analysis input workflow |

## Current development status

Stage 0 and the first Stage 1 smoke test have been started.

Confirmed environment:

```text
Abaqus version: Abaqus 2022
Solver: Abaqus/Standard
OS: Windows 10
IDE/compiler setup: Visual Studio integration, Intel Fortran/oneAPI expected
Unit system: mm-N-MPa
Working folder: D:\minlee\00_project\01_ADC\260710_umat
Initial element: C3D8 for clean UMAT verification
NLGEOM: OFF for Stage 1
```

A first isotropic linear elastic UMAT was created and successfully ran after correcting the `.inp` format.

Important lesson learned:

Abaqus input files must be compact and preprocessor-safe. Avoid blank lines between keywords and required data lines. In particular, this material block must remain contiguous:

```abaqus
*Material, name=MAT_UMAT
*User Material, constants=2
70000., 0.3
```

## Project philosophy

Do not implement the final model immediately. Build in independently verifiable stages:

```text
Stage 0: Abaqus/Fortran environment check
Stage 1: isotropic linear elastic UMAT
Stage 2: tensor utility module
Stage 3: Al matrix J2 plasticity
Stage 4: Al matrix modified GTN
Stage 5: two-phase Mori-Tanaka baseline
Stage 6: Si Weibull cracking coupling
Stage 7: three-phase Mori-Tanaka extension
Stage 8: ellipsoidal Eshelby tensor
Stage 9: ADC12 microstructure parameter input
Stage 10: ASTM E505 or RT/CT porosity-grade mapping
Stage 11: validation and sensitivity studies
```

Every stage must include:

- theory implemented
- UMAT variables used
- `PROPS` table
- `STATEV` table if needed
- Fortran source
- Abaqus `.inp` verification case
- expected output
- common errors
- pass/fail criteria

## Key modeling decisions already made

### Small strain first

Start with small-strain UMAT. Finite strain and objective stress-rate issues are postponed.

### Abaqus/Standard first

Target Abaqus/Standard, not Explicit.

### `DDSDDE` meaning

For every stage, `DDSDDE` must represent the tangent of the returned macro stress with respect to the macro strain increment. In the final Mori-Tanaka model, do not return only the Al matrix tangent as `DDSDDE`.

### Void treatment

Initial development should treat voids as part of the Al matrix GTN state variable rather than as a separate elastic phase. Later stages may explicitly model macrovoids through degraded material points or grade-dependent initialization.

### Inclusion morphology

Implement in the following order:

1. spherical Eshelby
2. oblate spheroid Eshelby
3. prolate spheroid Eshelby if morphology supports it
4. random-orientation averaging only after aligned cases are verified

Do not assume that a long feature in a 2D micrograph is oblate. Use the definitions:

```text
oblate:  a1 = a2 > a3, disk/plate-like
prolate: a1 > a2 = a3, rod/needle-like
```

## Physical admissibility requirements

All implementation stages must preserve basic mechanics:

- symmetric stress tensor
- consistent unit system
- positive elastic moduli
- `E > 0`
- `-1 < nu < 0.5`
- nonnegative plastic multiplier in plasticity
- Kuhn-Tucker conditions in return mapping
- nonnegative plastic dissipation
- nondecreasing equivalent plastic strain
- `0 <= f_void < 1`
- `0 <= damage <= 1`
- `0 <= cracked_fraction <= 1`
- no crack growth under purely compressive principal stress unless explicitly justified
- residual stiffness floor for fully damaged material if needed for convergence

## Repository expectations for Codex

Codex should create code and files directly under a repository structure similar to:

```text
repo/
  docs/
  src/
    stage1_elastic/
    stage2_tensor_utils/
    stage3_j2/
    stage4_gtn/
    stage5_mori_tanaka/
  tests/
    abaqus_inp/
    expected/
  scripts/
  examples/
  README.md
```

The first coding task should focus only on Stage 1 cleanup and documentation, then Stage 2 tensor utilities.
