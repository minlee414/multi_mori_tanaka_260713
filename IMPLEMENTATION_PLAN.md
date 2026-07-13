# IMPLEMENTATION_PLAN

## Implementation strategy

Build the UMAT as a sequence of independently verified stages. Never add two major physical mechanisms at the same time. A stage can be merged only when it has a working Abaqus verification case and documented expected behavior.

## Stage 0: Environment and repository setup

### Goal

Confirm Abaqus/Standard + Fortran + Visual Studio/Intel compiler workflow.

### Inputs

```text
Abaqus 2022
Windows 10
Visual Studio integration
Intel Fortran or oneAPI Fortran
Unit system: mm-N-MPa
Working directory: D:\minlee\00_project\01_ADC\260710_umat
```

### Tasks

1. Create repository structure.
2. Add `.gitignore` for Abaqus output files.
3. Add `README.md` with setup instructions.
4. Add `scripts/cleanup_abaqus_outputs.bat`.
5. Run Abaqus verification:

```bat
abaqus verify -user_std
```

### Pass criteria

- Abaqus user subroutine verification completes, or compiler issue is diagnosed.

### Risks

- Intel Fortran not installed.
- Visual Studio is installed but not connected to Intel Fortran.
- Abaqus command environment not initialized.

## Stage 1: Isotropic linear elastic UMAT

### Goal

Create the simplest working UMAT and verify against Abaqus built-in `*Elastic`.

### Files

```text
src/stage1_elastic/umat_elastic_v1.for
tests/abaqus_inp/stage1/single_elastic_umat.inp
tests/abaqus_inp/stage1/single_elastic_builtin.inp
tests/abaqus_inp/stage1/run_stage1.bat
docs/verification/stage1_elastic.md
```

### Theory

Small-strain isotropic linear elasticity:

```text
stress_new = stress_old + C_elastic * strain_increment
```

### `PROPS`

| Index | Name | Unit |
|---:|---|---|
| 1 | `E` | MPa |
| 2 | `NU` | dimensionless |

### `STATEV`

Not used.

### Verification model

- one C3D8 element
- size: `1 mm x 1 mm x 1 mm`
- x-min face fixed in `U1`
- x-max face prescribed `U1 = 0.001 mm`
- minimal constraints to remove rigid-body motion
- material: `E = 70000 MPa`, `nu = 0.3`

Expected approximate values:

```text
engineering strain in x = 0.001
S11 approximately 70 MPa for free lateral contraction
reaction force magnitude approximately 70 N if area = 1 mm^2
```

The exact pass criterion is agreement with built-in `*Elastic`, not exact manual value.

### Important `.inp` rule

Do not insert blank lines between keywords and data lines.

Correct:

```abaqus
*Material, name=MAT_UMAT
*User Material, constants=2
70000., 0.3
```

### Pass criteria

- both built-in and UMAT jobs complete
- stress and reaction force agree within tolerance
- no Abaqus preprocessor warnings due to blank lines

### Risks

- Abaqus `.inp` formatting error
- UMAT interface mismatch
- engineering shear stiffness error
- fixed-form line continuation issue

## Stage 2: Tensor utility module

### Goal

Create reusable tensor utilities in Abaqus Voigt notation and verify them independently.

### Files

```text
src/stage2_tensor_utils/tensor_utils.for
src/stage2_tensor_utils/umat_tensor_debug_v1.for
tests/abaqus_inp/stage2/single_tensor_uniaxial.inp
tests/abaqus_inp/stage2/single_tensor_shear.inp
docs/verification/stage2_tensor_utils.md
```

### Theory to implement

- hydrostatic/mean stress
- deviatoric stress
- von Mises stress
- principal stresses
- stress triaxiality
- Lode parameter or Lode-related function

### Development approach

1. Start with subroutines inside one `.for` file.
2. Print or store computed values in `STATEV` for Abaqus field output.
3. Later refactor into include/module style if stable.

### Suggested `STATEV`

| Index | Name | Meaning |
|---:|---|---|
| 1 | `SMEAN` | mean stress |
| 2 | `SEQV` | von Mises stress |
| 3 | `SP1` | max principal stress |
| 4 | `SP2` | middle principal stress |
| 5 | `SP3` | min principal stress |
| 6 | `TRIAX` | stress triaxiality |
| 7 | `LODE` | Lode parameter/function |

### Verification cases

1. uniaxial tension
2. hydrostatic tension
3. pure shear
4. compression

### Pass criteria

- computed `STATEV` values match analytic values within tolerance
- no confusion between tensor shear and engineering shear

## Stage 3: Al matrix J2 plasticity

### Goal

Implement single-phase Al matrix elastoplasticity before any damage or homogenization.

### Files

```text
src/stage3_j2/umat_j2_v1.for
tests/abaqus_inp/stage3/single_j2_tension.inp
tests/abaqus_inp/stage3/single_j2_unload.inp
docs/verification/stage3_j2.md
```

### Initial model

- small-strain J2 plasticity
- isotropic hardening
- radial return mapping
- approximate elastoplastic tangent acceptable for first version

### `PROPS` draft

| Index | Name | Unit | Meaning |
|---:|---|---|---|
| 1 | `E` | MPa | Young's modulus |
| 2 | `NU` | - | Poisson's ratio |
| 3 | `SIGY0` | MPa | initial yield stress |
| 4 | `HISO` | MPa | linear isotropic hardening modulus |

### `STATEV` draft

| Index | Name | Meaning |
|---:|---|---|
| 1 | `EQP` | equivalent plastic strain |
| 2 | `YIELD_FLAG` | 0 elastic, 1 plastic |

### Verification

- compare elastic region to Stage 1
- check yield onset near `SIGY0`
- check monotonic increase of `EQP`
- if possible compare with Abaqus built-in `*Plastic`

### Risks

- wrong radial return scaling
- negative plastic increment
- incorrect tangent causing slow convergence

## Stage 4: Modified GTN Al matrix

### Goal

Add ductile damage to the Al matrix.

### Files

```text
src/stage4_gtn/umat_gtn_v1.for
tests/abaqus_inp/stage4/single_gtn_tension.inp
tests/abaqus_inp/stage4/single_gtn_shear.inp
docs/verification/stage4_gtn.md
```

### Theory

Implement modified GTN with:

- void growth
- void nucleation
- shear damage
- coalescence/failure acceleration
- residual stiffness after severe damage if needed

### Development order

1. Original GTN without shear modification.
2. Add coalescence/failure effective void function.
3. Add shear damage term.
4. Add robust bounds and cutback suggestions.
5. Improve tangent.

### `STATEV` draft

| Index | Name |
|---:|---|
| 1 | `EQP` |
| 2 | `F_VOID` |
| 3 | `D_DAMAGE` |
| 4 | `SHEAR_DAMAGE` |
| 5 | `TRIAX` |
| 6 | `LODE` |
| 7 | `GTN_ITER` |
| 8 | `GTN_CONV_FLAG` |
| 9 | `FAIL_FLAG` |

### Verification

- uniaxial tension increases void fraction
- compression does not cause nonphysical void growth beyond model definition
- pure shear activates shear contribution only after implemented
- damage stays bounded

### Risks

- Newton iteration divergence
- post-peak localization
- mesh dependence
- singular stiffness when fully damaged

## Stage 5: Two-phase Mori-Tanaka baseline

### Goal

Couple Al matrix response with elastic Si inclusions using two-phase Mori-Tanaka homogenization.

### Files

```text
src/stage5_mori_tanaka/umat_mt2_v1.for
src/stage5_mori_tanaka/eshelby_spherical.for
src/stage5_mori_tanaka/mori_tanaka_2phase.for
tests/abaqus_inp/stage5/single_mt2_tension.inp
docs/verification/stage5_mt2.md
```

### Development order

1. purely elastic matrix + elastic Si inclusion
2. verify effective stiffness
3. matrix J2 + elastic Si
4. matrix GTN + elastic Si
5. outer iteration if needed

### Checks

- `v_Si = 0` gives matrix response
- `v_Si > 0` increases stiffness for stiff Si inclusions
- volume average stress is correct
- concentration tensor identity relation is checked

### Risks

- returning wrong `DDSDDE`
- matrix/inclusion strain concentration convention error
- Eshelby tensor implementation error

## Stage 6: Si Weibull cracking

### Goal

Add probabilistic Si particle cracking and pass cracked Si volume to GTN void nucleation.

### Files

```text
src/stage6_weibull/umat_mt2_weibull_v1.for
src/stage6_weibull/weibull_cracking.for
tests/abaqus_inp/stage6/single_weibull_tension.inp
docs/verification/stage6_weibull.md
```

### Development order

1. deterministic cracking threshold for debugging
2. Weibull probability without randomness, using expected cracked fraction
3. random-particle implementation with deterministic seed
4. coupling to GTN void nucleation

### State variables

- active Si fraction
- cracked Si fraction
- Si max principal stress
- particle cracking probability
- void nucleation increment from Si cracking

### Risks

- non-reproducible results
- double-counting cracked fraction
- cracking under compression

## Stage 7: Three-phase Mori-Tanaka

### Goal

Extend the phase model to Al matrix + Si + IMC.

### Development order

1. elastic matrix + two elastic inclusion phases
2. J2/GTN matrix + elastic Si + elastic IMC
3. optional IMC cracking only if justified

### Verification

- `v_IMC = 0` recovers Stage 5
- `v_Si = v_IMC = 0` recovers matrix model
- phase volume fraction checks pass

## Stage 8: Ellipsoidal Eshelby tensor

### Goal

Replace spherical inclusion assumption with ellipsoidal morphology candidates.

### Development order

1. refactor spherical Eshelby interface
2. add oblate spheroid
3. add prolate spheroid
4. verify aspect ratio = 1 limit
5. explore orientation averaging only later

### Risks

- axis convention errors
- wrong oblate/prolate interpretation from 2D images
- Voigt mapping errors

## Stage 9: ADC12 parameter input

### Goal

Create documented ADC12 parameter templates.

### Deliverables

```text
data/parameters/adc12_template_public.csv
docs/parameters/adc12_parameter_notes.md
```

### Requirements

Every parameter must include:

- name
- unit
- value or placeholder
- source/status
- calibration method
- sensitivity priority

## Stage 10: Porosity grade mapping

### Goal

Map ASTM E505 or RT/CT grade descriptors to constitutive parameters.

### Deliverables

```text
data/parameters/porosity_grade_template.csv
docs/parameters/porosity_grade_mapping.md
```

### Rules

- grade is not mechanical property
- grade maps to porosity statistics and model parameters
- unclear mappings are marked calibration required

## Stage 11: Validation and sensitivity

### Goal

Validate final model against experiments or synthetic public test cases.

### Test families

- single element tension
- single element compression
- pure shear
- hydrostatic tension/compression
- notched tension
- center-hole specimen
- mesh sensitivity
- time increment sensitivity
- parameter sensitivity

## Immediate next coding task for Codex

Start by creating the repository skeleton and Stage 1 files with compact `.inp` formatting. Then implement Stage 2 tensor utility scaffolding.

Do not begin GTN, Mori-Tanaka, Weibull, IMC, or ellipsoidal Eshelby until Stage 1 and Stage 2 are documented and verified.
