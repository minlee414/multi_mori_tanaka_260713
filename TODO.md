# TODO

## Immediate priority

- [x] Create repository skeleton.
- [x] Add `.gitignore` for Abaqus output files.
- [x] Add root `README.md` explaining project scope, security constraints, and stage workflow.
- [x] Add `PROJECT_CONTEXT.md`, `PRODUCT_SPEC.md`, `TECH_SPEC.md`, `IMPLEMENTATION_PLAN.md`, and `TODO.md` to repo root.
- [x] Create `src/stage1_elastic/`.
- [x] Add `umat_elastic_v1.for`.
- [x] Create `tests/abaqus_inp/stage1/`.
- [x] Add compact `single_elastic_umat.inp` with no dangerous blank lines.
- [x] Add compact `single_elastic_builtin.inp` with no dangerous blank lines.
- [x] Add `run_stage1.bat`.
- [x] Add `docs/verification/stage1_elastic.md`.

Current status: Stage 1 files and automated ODB comparison are implemented and
statically checked. Solver execution remains required in a configured Abaqus
2022 and Intel Fortran/oneAPI environment before Stage 1 is declared verified.

## Stage 0: Environment

- [x] Document target/previously confirmed environment:
  - Abaqus 2022
  - Abaqus/Standard
  - Windows 10
  - Visual Studio integration
  - Intel Fortran/oneAPI expected
  - mm-N-MPa
  - working path `D:\minlee\00_project\01_ADC\260710_umat`
- [x] Add command for checking user-subroutine setup:

```bat
abaqus verify -user_std
```

- [x] Document common setup failures and fixes.

## Stage 1: Elastic UMAT

- [x] Ensure UMAT uses Abaqus 2022-compatible signature.
- [x] Ensure `INCLUDE 'ABA_PARAM.INC'` is present.
- [x] Read:
  - `E = PROPS(1)`
  - `NU = PROPS(2)`
- [x] Validate:
  - `E > 0`
  - `-1 < NU < 0.5`
- [x] Compute:
  - `MU = E/(2*(1+NU))`
  - `LAMBDA = E*NU/((1+NU)*(1-2*NU))`
- [x] Zero `DDSDDE` before assignment.
- [x] Fill isotropic elastic stiffness.
- [x] Use `MU`, not `2*MU`, for engineering shear entries.
- [x] Update stress incrementally:

```fortran
STRESS(I) = STRESS(I) + DDSDDE(I,J)*DSTRAN(J)
```

- [ ] Run built-in elastic case.
- [ ] Run UMAT elastic case.
- [ ] Compare `S11`, `S22`, `S33`, `RF1`.
- [ ] Save result notes in `docs/verification/stage1_elastic.md`.

## Stage 1 `.inp` cleanup checklist

- [x] No blank lines between `*User Material` and constants.
- [x] No blank lines inside `*Material` block.
- [x] No blank lines inside `*Solid Section` block.
- [x] No blank lines inside `*Boundary` block.
- [x] ASCII only.
- [x] No Korean comments in `.inp`.
- [x] Job names are ASCII and simple.

## Stage 2: Tensor utilities

- [ ] Create `src/stage2_tensor_utils/`.
- [ ] Decide fixed-form `.for` or free-form `.f90`. Prefer `.for` initially.
- [ ] Implement `HYDROSTATIC_STRESS`.
- [ ] Implement `DEVIATORIC_STRESS`.
- [ ] Implement `VON_MISES_STRESS`.
- [ ] Implement `PRINCIPAL_STRESS_3D`.
- [ ] Implement `STRESS_TRIAXIALITY`.
- [ ] Implement `LODE_PARAMETER` or placeholder with documentation.
- [ ] Create debug UMAT that writes tensor utility outputs to `STATEV`.
- [ ] Create tensor verification `.inp` files.
- [ ] Document analytic expected values.

## Stage 2 verification cases

- [ ] Uniaxial tension: `[100,0,0,0,0,0]`.
- [ ] Hydrostatic tension: `[100,100,100,0,0,0]`.
- [ ] Pure shear: `[0,0,0,50,0,0]`.
- [ ] Compression: `[-100,0,0,0,0,0]`.
- [ ] Confirm von Mises results.
- [ ] Confirm principal stress ordering.
- [ ] Confirm stress triaxiality sign convention.

## Stage 3: J2 plasticity

- [ ] Start only after Stage 2 verification is complete.
- [ ] Define J2 `PROPS` table.
- [ ] Define J2 `STATEV` table.
- [ ] Implement elastic trial stress.
- [ ] Implement von Mises yield function.
- [ ] Implement radial return.
- [ ] Update equivalent plastic strain.
- [ ] Add approximate tangent.
- [ ] Create single-element tension input.
- [ ] Compare with Abaqus built-in plasticity if possible.

## Stage 4: Modified GTN

- [ ] Start only after Stage 3 is verified.
- [ ] Decide pressure sign convention.
- [ ] Define GTN `PROPS` table.
- [ ] Define GTN `STATEV` table.
- [ ] Implement original GTN first.
- [ ] Add coalescence/failure effective void term.
- [ ] Add shear-modified term.
- [ ] Add variable bounds.
- [ ] Add failure/residual stiffness strategy.
- [ ] Add `PNEWDT` cutback option if damage increment is too large.
- [ ] Create tension, compression, shear, and hydrostatic verification tests.

## Stage 5: Two-phase Mori-Tanaka

- [ ] Start only after matrix model is verified.
- [ ] Implement elastic matrix + elastic Si first.
- [ ] Implement spherical Eshelby tensor.
- [ ] Implement two-phase concentration tensor.
- [ ] Compute phase strains.
- [ ] Compute phase stresses.
- [ ] Compute homogenized stress.
- [ ] Compute homogenized tangent approximation.
- [ ] Check `v_Si = 0` limit.
- [ ] Check volume average consistency.

## Stage 6: Weibull cracking

- [ ] Implement deterministic cracking test mode first.
- [ ] Implement Weibull probability.
- [ ] Clamp probability to `[0,1]`.
- [ ] Ignore cracking when max principal stress is compressive.
- [ ] Track active Si fraction.
- [ ] Track cracked Si fraction.
- [ ] Pass cracked fraction increment to GTN void nucleation.
- [ ] Add deterministic seed strategy.

## Stage 7: Three-phase Mori-Tanaka

- [ ] Add IMC elastic phase.
- [ ] Define IMC `PROPS`.
- [ ] Verify `v_IMC = 0` two-phase limit.
- [ ] Verify `v_Si = v_IMC = 0` matrix limit.
- [ ] Do not add IMC cracking until data supports it.

## Stage 8: Ellipsoidal Eshelby

- [ ] Refactor Eshelby shape interface.
- [ ] Add shape flag:
  - `0 = spherical`
  - `1 = oblate`
  - `2 = prolate`
- [ ] Define aspect ratio convention.
- [ ] Verify aspect ratio = 1 spherical limit.
- [ ] Add notes on 2D image interpretation limits.

## Stage 9: ADC12 parameter management

- [ ] Create public ADC12 parameter template.
- [ ] Label every value by source/status.
- [ ] Separate literature values from calibration values.
- [ ] Do not include confidential data.
- [ ] Add sensitivity-priority column.

## Stage 10: Porosity grade mapping

- [ ] Create porosity grade template.
- [ ] Treat ASTM E505/RT/CT grade as descriptor, not direct property.
- [ ] Map grade to `f0`, macrovoid probability, microvoid distribution, void size distribution, and possible parameter modifiers.
- [ ] Mark unknown mappings as calibration required.

## Stage 11: Validation

- [ ] Prepare single-element validation suite.
- [ ] Prepare notched tension model if public geometry is available.
- [ ] Prepare center-hole model if public geometry is available.
- [ ] Compare force-displacement response.
- [ ] Compare fracture displacement scatter.
- [ ] Run mesh sensitivity.
- [ ] Run time increment sensitivity.
- [ ] Export key `STATEV` fields.

## Documentation TODO

- [ ] Explain UMAT arguments in beginner-friendly terms.
- [ ] Explain `PROPS` vs `STATEV`.
- [ ] Explain Abaqus engineering shear convention.
- [ ] Explain why `DDSDDE` matters for Abaqus/Standard.
- [ ] Explain why the final `DDSDDE` must be homogenized macro tangent.
- [ ] Explain why ASTM E505 grade is not a direct material property.
- [ ] Explain oblate vs prolate definitions.

## Confidentiality TODO

- [ ] Add `docs/security_and_data_policy.md`.
- [ ] Add warning not to commit raw company data.
- [ ] Add placeholder directory for private local data in `.gitignore`:

```text
private_data/
company_data/
raw_ct/
raw_rt/
```

## Future optional tasks

- [ ] Add Python post-processing scripts for ODB or CSV outputs.
- [ ] Add numerical tangent checker.
- [ ] Add parameter sensitivity runner.
- [ ] Add calibration workflow documentation.
- [ ] Add CI-style static checks for text files and formatting, excluding Abaqus execution.
