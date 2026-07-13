# Stage 1 isotropic elastic UMAT verification

## Scope

Stage 1 implements only small-strain, three-dimensional, isotropic linear
elasticity for Abaqus/Standard. It contains no plasticity, damage,
homogenization, particle cracking, or morphology model.

## Parameters

| `PROPS` index | Name | Value in test | Unit | Status |
|---:|---|---:|---|---|
| 1 | `E` | 70000 | MPa | example value; calibration required |
| 2 | `NU` | 0.3 | - | example value; calibration required |

No `STATEV` variables are used.

## Model and boundary conditions

The verification model is one 1 mm x 1 mm x 1 mm C3D8 element. Symmetry-type
constraints set `U1=0` at `x=0`, `U2=0` at `y=0`, and `U3=0` at `z=0`.
The `x=1 mm` face receives `U1=0.001 mm`. This removes rigid motion while
allowing Poisson contraction on the positive lateral faces.

Two otherwise identical input files are supplied:

- `single_elastic_builtin.inp`: Abaqus built-in `*Elastic`
- `single_elastic_umat.inp`: `*User Material` with `umat_elastic_v1.for`

The input files are ASCII and keep keyword/data blocks contiguous.

## Expected behavior

For the example properties and unit cube:

```text
E11 approximately 0.001
S11 approximately 70 MPa
S22 and S33 approximately 0 MPa
sum of RF1 on XMAX approximately -70 N
```

The reaction-force sign depends on the reported nodal convention; compare the
signed values between the two models. Agreement with the built-in model is the
formal criterion.

## Commands

From an initialized Abaqus Command prompt:

```bat
abaqus verify -user_std
cd /d <repository>\tests\abaqus_inp\stage1
run_stage1.bat
```

Or run the jobs separately:

```bat
abaqus job=single_elastic_builtin input=single_elastic_builtin.inp interactive
abaqus job=single_elastic_umat input=single_elastic_umat.inp user=../../../src/stage1_elastic/umat_elastic_v1.for interactive
abaqus python compare_stage1.py
```

## Automated comparison

`compare_stage1.py` opens both ODB files, reads the last frame of step `LOAD`,
and compares average integration-point `S11`, `S22`, `S33`, plus the sum of
nodal `RF1` over `XMAX`. A value passes when

```text
abs(built-in - UMAT) <= 1.0e-6 + 1.0e-6 * max(abs(built-in), abs(UMAT))
```

The script exits with code zero only when every quantity passes.

## Common failures

- `CompileError`: run `abaqus verify -user_std` and check the supported Visual
  Studio/Intel Fortran integration.
- UMAT signature error: compare the final step arguments with the UMAT template
  from the local Abaqus 2022 installation.
- Input preprocessing error: check for inserted blank lines between Abaqus
  keywords and their data.
- Incorrect shear response: confirm `DDSDDE(4,4:6)` diagonal entries use `MU`,
  not `2*MU`.
- Old ODB or lock file: run the cleanup helper from the test directory before
  rerunning.

## Pass checklist before Stage 2

- [ ] `abaqus verify -user_std` completes, or every toolchain issue is resolved.
- [ ] The built-in elastic job completes without preprocessing errors.
- [ ] The UMAT compiles and its job completes without solver errors.
- [ ] `S11`, `S22`, `S33`, and loaded-face `RF1` all pass the comparison script.
- [ ] `S11` and `RF1` are consistent with the nominal 70 MPa and 70 N checks.
- [ ] Lateral stresses are approximately zero.
- [ ] The UMAT shear tangent is confirmed as `MU` under engineering shear.
- [ ] No confidential or uncalibrated production data has been added.
- [ ] Actual Abaqus version, compiler version, and test result are recorded.

Stage 2 tensor utilities must not begin until these checks pass.

