---
name: 3d-print-generator
description: Convert an authorized 3D design specification into a printable 3D model and validated print preparation package using configurable geometry and slicing tools.
---

# 3D Print Generator

## Purpose

Prepare 3D-printable models and associated manufacturing instructions from a design specification.

The skill coordinates geometry generation, model validation and slicing preparation. It does not assume that a geometrically valid model is automatically safe or suitable to manufacture.

## Activation conditions

Activate when:
- A 3D model is requested.
- An existing design must be adapted for printing.
- A composed workflow requires a printable physical component.

## Inputs

- Design specification.
- Dimensions and tolerances.
- Intended material.
- Printer characteristics.
- Manufacturing constraints.
- Required output format.
- Mechanical requirements, if applicable.
- Configured CAD, geometry or slicing provider.

## Outputs

- Generated or modified 3D model.
- Model format and dimensions.
- Geometry validation report.
- Print orientation proposal.
- Support and infill recommendations, where supported.
- Slicing output, if requested and supported.
- Manufacturing limitations and unresolved issues.
- Provenance information.

## Procedure

1. Validate the design specification.
2. Identify required dimensions, tolerances and material constraints.
3. Check printer and manufacturing capabilities.
4. Generate or modify the model using the configured geometry tools.
5. Validate mesh integrity and geometric consistency.
6. Identify non-manifold geometry, open surfaces, self-intersections and other relevant defects.
7. Evaluate print orientation and support requirements.
8. Prepare slicing parameters within the printer's documented limits.
9. Generate the requested manufacturing output.
10. Validate the resulting files.
11. Report any assumptions or limitations.

## Preconditions

- A sufficiently defined design specification exists.
- Relevant printer and material constraints are known.
- A suitable geometry-generation or CAD tool is configured.

## Postconditions

- The generated model is available in the requested format or the operation reports failure.
- Geometry validation results are recorded.
- Print-preparation assumptions are explicit.
- Unverified mechanical properties are not presented as established facts.

## Safety constraints

- Do not assume that a printable model is structurally adequate.
- Do not claim load-bearing capability without suitable engineering analysis.
- Do not ignore material temperature, chemical or mechanical limitations.
- Do not bypass printer operating limits.
- Do not generate manufacturing instructions for prohibited or unsafe objects.
- Do not treat successful slicing as proof of successful physical manufacture.

## Failure handling

If geometry is invalid:
- Identify the defect.
- Attempt correction only within the authorized design scope.
- Revalidate the corrected geometry.
- Reject unresolved defects.

If printer or material specifications are missing:
- Identify the missing information.
- Avoid inventing machine-specific settings.
- Return a model-only result if appropriate.

## Verification

Validation may include:
- Mesh integrity.
- Dimensional consistency.
- Wall thickness.
- Overhang analysis.
- Printer build-volume compatibility.
- Slicing validation.
- Material and process compatibility.

Mechanical performance requires separate engineering verification.

## Dependencies

Optional:
- CAD systems.
- Parametric geometry libraries.
- Mesh processing.
- STL, 3MF and STEP readers or writers.
- Slicing software.
- Printer profiles.
- Material databases.

No particular CAD or slicing provider is mandatory.