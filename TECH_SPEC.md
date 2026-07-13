# TECH_SPEC

## Target platform

```text
Abaqus: Abaqus 2022
Solver: Abaqus/Standard
OS: Windows 10
Compiler: Intel Fortran or Intel oneAPI Fortran integrated with Visual Studio
Unit system: mm-N-MPa
Initial working directory: D:\minlee\00_project\01_ADC\260710_umat
```

## Language and file formats

- Fortran for UMAT source files.
- Abaqus `.inp` files for verification tests.
- Markdown for documentation.
- Optional Python only for post-processing outside Abaqus, not required for UMAT execution.

## Fortran format policy

For Abaqus UMAT compatibility and beginner readability, start with fixed-form `.for` files.

Rules:

- first 6 columns are reserved in fixed-form Fortran
- continuation lines use a nonblank continuation marker in column 6, e.g. `     1`
- comments may start with `C` in column 1
- avoid long lines
- keep variable names clear and short enough for old compiler compatibility

Later, `.f90` free-form modules may be introduced only after the basic Abaqus compile path is stable.

## Abaqus input file policy

Abaqus `.inp` files must be compact and preprocessor-safe.

Rules:

- no blank line between a keyword and its required data lines
- no blank line inside material blocks
- no blank line inside section blocks
- no blank line inside boundary blocks
- no Korean comments in early verification `.inp` files
- comments must start with `**`
- use ASCII characters only in `.inp` examples
- avoid spaces and non-ASCII characters in job names

Correct UMAT material block:

```abaqus
*Material, name=MAT_UMAT
*User Material, constants=2
70000., 0.3
```

Incorrect:

```abaqus
*Material, name=MAT_UMAT
*User Material, constants=2

70000., 0.3
```

## UMAT interface

Use the Abaqus/Standard UMAT signature compatible with Abaqus 2022:

```fortran
      SUBROUTINE UMAT(STRESS,STATEV,DDSDDE,SSE,SPD,SCD,
     1 RPL,DDSDDT,DRPLDE,DRPLDT,
     2 STRAN,DSTRAN,TIME,DTIME,TEMP,DTEMP,PREDEF,DPRED,
     3 CMNAME,NDI,NSHR,NTENS,NSTATV,PROPS,NPROPS,
     4 COORDS,DROT,PNEWDT,CELENT,DFGRD0,DFGRD1,
     5 NOEL,NPT,LAYER,KSPT,JSTEP,KINC)
```

Include:

```fortran
      INCLUDE 'ABA_PARAM.INC'
```

If the local Abaqus 2022 installation uses a `KSTEP` style signature, adapt only the final step argument area to the local template.

## Abaqus Voigt notation

For 3D solid elements:

```text
NTENS = 6
NDI   = 3
NSHR  = 3
```

Stress/strain ordering:

| Index | Component |
|---:|---|
| 1 | 11 |
| 2 | 22 |
| 3 | 33 |
| 4 | 12 |
| 5 | 13 |
| 6 | 23 |

Abaqus UMAT uses engineering shear strain components:

```text
DSTRAN(4) = gamma_12 = 2 epsilon_12
DSTRAN(5) = gamma_13 = 2 epsilon_13
DSTRAN(6) = gamma_23 = 2 epsilon_23
```

Therefore, isotropic elastic shear stiffness entries are:

```fortran
DDSDDE(4,4) = MU
DDSDDE(5,5) = MU
DDSDDE(6,6) = MU
```

not `2*MU`.

## Stage 1 elastic UMAT technical requirements

### Inputs

`PROPS`:

| Index | Variable | Unit | Requirement |
|---:|---|---|---|
| 1 | `E` | MPa | `E > 0` |
| 2 | `NU` | dimensionless | `-1 < NU < 0.5` |

### Outputs

- `STRESS(NTENS)` updated incrementally
- `DDSDDE(NTENS,NTENS)` set to isotropic elastic stiffness
- `STATEV` unused

### Constitutive law

Small-strain isotropic linear elasticity:

```text
sigma_{n+1} = sigma_n + C : delta_epsilon
```

Lame constants:

```text
MU     = E / (2 * (1 + NU))
LAMBDA = E * NU / ((1 + NU) * (1 - 2 * NU))
```

Stiffness matrix for 3D solid:

```text
C11 = C22 = C33 = LAMBDA + 2 MU
C12 = C13 = C21 = C23 = C31 = C32 = LAMBDA
C44 = C55 = C66 = MU
```

### Stress update

```fortran
      DO I = 1, NTENS
         DO J = 1, NTENS
            STRESS(I) = STRESS(I) + DDSDDE(I,J)*DSTRAN(J)
         END DO
      END DO
```

## Stage 2 tensor utilities technical requirements

Create reusable utilities for 6-component Abaqus Voigt stress vectors.

### Required routines

Suggested routine names:

```fortran
BUILD_ISO_STIFFNESS(E,NU,NTENS,DDSDDE)
HYDROSTATIC_STRESS(STRESS,PRESS)
DEVIATORIC_STRESS(STRESS,SDEV)
VON_MISES_STRESS(STRESS,SEQV)
PRINCIPAL_STRESS_3D(STRESS,SP1,SP2,SP3)
STRESS_TRIAXIALITY(STRESS,ETA)
LODE_PARAMETER(STRESS,LODE)
```

### Sign convention

Abaqus stress is positive in tension. For GTN, choose and document one pressure convention.

Candidate convention:

```text
sigma_m = (S11 + S22 + S33) / 3
p_tension_positive = sigma_m
p_compression_positive = -sigma_m
```

The final GTN equations must use one convention consistently.

### Verification cases

1. Uniaxial tension: `S = [100,0,0,0,0,0]`
   - hydrostatic mean stress = `33.3333 MPa`
   - von Mises stress = `100 MPa`

2. Hydrostatic tension: `S = [100,100,100,0,0,0]`
   - deviatoric stress = zero
   - von Mises stress = zero

3. Pure shear: `S = [0,0,0,50,0,0]`
   - von Mises stress = `sqrt(3) * 50`

4. Compression: `S = [-100,0,0,0,0,0]`
   - von Mises stress = `100 MPa`
   - mean stress = `-33.3333 MPa`

## Stage 3 J2 plasticity technical requirements

### Initial scope

Small-strain, rate-independent, isotropic J2 plasticity for Al matrix.

### State variables

Suggested initial `STATEV`:

| Index | Name | Meaning | Unit |
|---:|---|---|---|
| 1 | `EQP` | equivalent plastic strain | dimensionless |
| 2 | `PLASTIC_FLAG` | 0 elastic, 1 plastic | dimensionless |

### Algorithm

- compute trial stress
- compute trial deviatoric stress
- compute trial von Mises stress
- evaluate yield function
- elastic update if inside yield surface
- radial return if plastic
- update `EQP`
- return tangent, initially approximate elastoplastic tangent if consistent tangent is delayed

### Hardening

Start with a simple hardening law. Later add Swift/Voce/Swift-Voce.

## Stage 4 modified GTN technical requirements

### State variables

Suggested additional `STATEV`:

| Name | Meaning |
|---|---|
| `F_VOID` | void volume fraction |
| `D_DAMAGE` | accumulated damage |
| `SHEAR_DAMAGE` | shear damage contribution |
| `TRIAXIALITY` | stress triaxiality |
| `LODE` | Lode parameter/function |
| `GTN_CONV_FLAG` | convergence status |
| `FAILURE_FLAG` | failed material point indicator |

### Requirements

- validate `0 <= f < 1`
- validate `0 <= D <= 1`
- validate `0 <= f0 < fc < ff < 1`
- implement growth and nucleation separately
- implement shear term separately
- use residual stiffness floor for failure if needed
- use `PNEWDT` to suggest cutback under severe damage increments if needed

## Stage 5 Mori-Tanaka technical requirements

### Scope

Two-phase baseline:

```text
matrix: Al matrix, J2 or GTN
inclusion: Si elastic particle
```

### Required data

| Variable | Meaning |
|---|---|
| `E_AL`, `NU_AL` | matrix elasticity |
| `E_SI`, `NU_SI` | Si elasticity |
| `V_SI` | Si volume fraction |
| `SHAPE_FLAG` | spherical first |

### Required checks

- `0 <= V_SI < 1`
- `V_AL = 1 - V_SI`
- if `V_SI = 0`, model returns Al matrix response
- `sum(v_i A_i) = I` check for concentration tensors
- homogenized stress equals phase volume average

## Stage 6 Weibull cracking technical requirements

### Probability law

Use a Weibull-type probability for brittle particle cracking:

```text
B = 1 - exp(-(V/V0) * (sigma_1/sigma_f)^m)
```

where `sigma_1` is the maximum principal tensile stress in the Si phase.

### Important safeguards

- if `sigma_1 <= 0`, set cracking increment to zero
- clamp `B` to `[0,1]`
- cracked fraction cannot decrease
- active Si fraction cannot become negative
- random seed strategy must be deterministic per element/integration point if randomness is used

## Stage 7 three-phase Mori-Tanaka technical requirements

Add IMC as a second inclusion phase:

```text
Al matrix + Si inclusion + IMC inclusion
```

Initial IMC treatment:

- elastic inclusion
- no cracking unless data exists

Checks:

- `v_Al + v_Si + v_IMC = 1` or explicitly define remaining volume
- `v_IMC = 0` recovers two-phase model
- `v_Si = v_IMC = 0` recovers matrix model

## Stage 8 ellipsoidal Eshelby technical requirements

### Supported shapes

| Flag | Meaning |
|---:|---|
| 0 | spherical |
| 1 | oblate spheroid |
| 2 | prolate spheroid |

### Aspect ratio

Document clearly. Suggested convention:

```text
AR = major_axis / minor_axis >= 1
```

But make oblate/prolate definitions explicit because axis assignment differs.

### Checks

- `AR = 1` recovers spherical Eshelby
- tensor symmetries are preserved
- Voigt mapping is verified
- orientation assumption is documented

## Suggested repository structure

```text
repo/
  README.md
  PROJECT_CONTEXT.md
  PRODUCT_SPEC.md
  TECH_SPEC.md
  IMPLEMENTATION_PLAN.md
  TODO.md
  docs/
    theory/
    verification/
  src/
    stage1_elastic/
      umat_elastic_v1.for
    stage2_tensor_utils/
    stage3_j2/
    stage4_gtn/
    stage5_mori_tanaka/
  tests/
    abaqus_inp/
      stage1/
      stage2/
    expected/
  scripts/
    cleanup_abaqus_outputs.bat
    run_stage1.bat
```

## Build and run commands

Stage 1 example:

```bat
cd /d D:\minlee\00_project\01_ADC\260710_umat\repo\tests\abaqus_inp\stage1
abaqus job=single_elastic_builtin input=single_elastic_builtin.inp interactive
abaqus job=single_elastic_umat input=single_elastic_umat.inp user=..\..\..\src\stage1_elastic\umat_elastic_v1.for interactive
```

## Abaqus output files to ignore

Add to `.gitignore`:

```text
*.odb
*.lck
*.log
*.msg
*.dat
*.sta
*.com
*.prt
*.sim
*.mdl
*.stt
*.res
*.fil
*.pac
*.sel
*.023
*.abq
```
