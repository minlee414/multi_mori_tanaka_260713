# PRODUCT_SPEC

## Product goal

Develop a staged research codebase for an Abaqus/Standard UMAT that predicts the mechanical and ductile fracture response of HPDC ADC12 aluminum alloy using microstructure- and porosity-informed constitutive modeling.

The final product should allow a user to provide an ADC12 material parameter set based on microstructure statistics, RT/CT porosity descriptors, or ASTM E505-like quality grades, then run Abaqus/Standard simulations using the corresponding UMAT.

## Target users

Primary user:

- graduate researcher developing and validating the model

Secondary users:

- research collaborators
- code reviewers
- future maintainers
- engineers who need traceable material-parameter mapping from casting quality indicators to structural FE inputs

## Non-goals

This project is not intended to:

- provide a certified production material card
- directly convert ASTM E505 grade into mechanical properties without calibration
- expose company confidential data
- reproduce a prior thesis implementation verbatim
- skip stage-by-stage verification
- implement a complete GTN-Mori-Tanaka-Weibull model in one step

## Main product capabilities

### Capability 1: Stage 1 elastic UMAT

Abaqus/Standard UMAT for isotropic linear elasticity.

Inputs through `PROPS`:

| Index | Name | Unit | Meaning |
|---:|---|---|---|
| `PROPS(1)` | `E` | MPa | Young's modulus |
| `PROPS(2)` | `nu` | dimensionless | Poisson's ratio |

Outputs:

- updated `STRESS`
- elastic `DDSDDE`
- no `STATEV`

Verification:

- single C3D8 element uniaxial tension
- compare to Abaqus built-in `*Elastic`

Pass criteria:

- UMAT job completes
- built-in job completes
- `S11`, `S22`, `S33`, and reaction force agree within a small tolerance

### Capability 2: tensor utility module

Reusable tensor utilities for 3D Abaqus Voigt notation.

Required functions/subroutines:

- zero vector/matrix helpers
- isotropic stiffness construction
- hydrostatic stress
- deviatoric stress
- von Mises equivalent stress
- principal stress calculation
- stress triaxiality
- Lode angle parameter or Lode-related function
- engineering shear convention documentation

Verification:

- uniaxial stress
- hydrostatic stress
- pure shear stress
- compression stress

### Capability 3: Al matrix J2 plasticity

Single-phase Al matrix elastoplasticity with isotropic hardening.

Hardening options:

- tabular stress-plastic strain curve
- Swift law
- Voce law
- Swift-Voce combined law, later

State variables:

| Name | Meaning |
|---|---|
| equivalent plastic strain | accumulated Al matrix plastic strain |
| plastic flag | optional elastic/plastic indicator |

Verification:

- single element tension
- single element unloading if supported
- comparison to Abaqus built-in plasticity when using equivalent hardening data

### Capability 4: modified GTN Al matrix damage

Add ductile damage to the Al matrix.

State variables:

- equivalent plastic strain
- void fraction `f`
- damage `D`
- accumulated shear damage
- stress triaxiality
- Lode parameter
- convergence flag
- failure flag

Required physics:

- void growth
- void nucleation
- shear damage contribution
- coalescence and failure thresholds
- residual stiffness floor if needed

Verification:

- uniaxial tension
- compression
- pure shear
- hydrostatic tension/compression
- monotonicity and bounds of `f` and `D`

### Capability 5: two-phase Mori-Tanaka baseline

Mean-field homogenization for Al matrix + Si elastic inclusions.

Features:

- spherical Eshelby tensor first
- Si inclusion elastic response
- Al matrix response from J2 or modified GTN module
- phase strain concentration tensor
- phase stress computation
- homogenized stress
- homogenized tangent approximation

Verification:

- `v_Si = 0` reduces to Al matrix model
- spherical inclusion stiffness response is physically plausible
- volume-averaged stress and strain are consistent
- `sum(v_i A_i) = I` approximately satisfied

### Capability 6: Weibull Si particle cracking

Probabilistic brittle cracking of Si inclusions.

Inputs:

- Si particle volume distribution parameters
- Weibull reference volume `V0`
- Weibull strength `sigma_f`
- Weibull modulus `m`
- number of particle samples per integration point
- random seed strategy

Outputs/state variables:

- active Si fraction
- cracked Si fraction
- maximum principal stress in Si phase
- void nucleation increment passed to GTN

Requirements:

- cracking probability must stay in `[0,1]`
- cracking is irreversible
- compressive maximum principal stress should not increase cracking probability
- reproducibility must be supported

### Capability 7: three-phase Mori-Tanaka

Extend two-phase model to:

```text
Al matrix + eutectic Si + IMC
```

IMC first treatment:

- elastic brittle inclusion
- no cracking unless justified by data

Verification:

- `v_IMC = 0` reduces to two-phase model
- `v_Si = 0` and `v_IMC = 0` reduces to Al matrix model
- phase volume fractions are validated

### Capability 8: ellipsoidal Eshelby tensor

Implement morphology effects.

Supported inclusion shapes:

- spherical
- oblate spheroid
- prolate spheroid, if needed

Requirements:

- aspect ratio = 1 must recover spherical behavior
- shape flag must be explicit
- orientation assumption must be explicit
- Voigt conversion and engineering shear convention must be documented

### Capability 9: ADC12 parameter management

Provide templates for parameter sets:

- Al matrix elastic properties
- Al hardening parameters
- GTN parameters
- Si elastic properties
- Si volume fraction
- Si size/aspect-ratio distribution
- IMC elastic properties
- IMC volume fraction
- IMC aspect-ratio distribution
- porosity statistics

Data status labels:

- `literature`
- `experiment`
- `calibrated`
- `assumed`
- `sensitivity`
- `confidential_placeholder`

### Capability 10: porosity-grade mapping

Map inspection descriptors to model parameters.

Inputs may include:

- ASTM E505-like grade ID
- RT porosity category
- CT measured void fraction
- macrovoid probability
- microvoid distribution
- void size distribution

Outputs:

- initial void fraction `f0`
- macrovoid assignment probability
- microvoid distribution parameters
- optional GTN/Weibull parameter modifiers

Important rule:

ASTM E505 grade must not be treated as a mechanical property by itself. It is an inspection descriptor that requires calibration or statistical mapping.

## User-facing deliverables

At each stage, deliver:

- Fortran source code
- clean Abaqus `.inp` verification file
- expected results
- README for running the test
- pass/fail checklist
- explanation of `PROPS` and `STATEV`

## Required repository behavior

The repository must support:

- direct use by Codex for coding
- direct execution by user in Abaqus Command on Windows
- compact `.inp` files without dangerous blank lines
- no confidential data in examples
- versioned stage folders

## Definition of done for Stage 1

Stage 1 is done when:

- `umat_elastic_v1.for` compiles with Abaqus 2022
- `single_elastic_umat.inp` runs successfully
- `single_elastic_builtin.inp` runs successfully
- stress and reaction force are checked against the built-in case
- a README documents all commands and expected results
- `.inp` files have no blank-line formatting issues

## Definition of done for final research prototype

The final prototype is done when:

- stage-by-stage verification has been completed
- final UMAT can run representative structure-level tests
- model reduces correctly to simpler limits
- parameters are documented with source/status labels
- damage and cracking variables are bounded and physically admissible
- mesh and time increment sensitivity are evaluated
- no confidential information is embedded in the repo
