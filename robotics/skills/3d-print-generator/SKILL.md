---
name: "3d-print-generator"
description: "Supports model preparation, mesh validation, printer and material compatibility checks, slicing preparation and manufacturing-output verification."
domain: "robotics.3d-printing"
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

## **What we have defined**

8 skill definitions drafted

| Package              | Role                                 | Status  |
| -------------------- | ------------------------------------ | ------- |
| Environment Surveyor | Perception and environmental context | Drafted |
| Skill Learner        | Candidate skill acquisition          | Drafted |
| Skill Refiner        | Evidence-based improvement           | Drafted |
| Skill Composer       | Workflow construction                | Drafted |
| Item Sorter          | Object handling and sorting          | Drafted |
| PCB Assembler        | Precision electronics assembly       | Drafted |
| Image Generator      | Visual asset generation              | Drafted |
| 3D Print Generator   | CAD and manufacturing preparation    | Drafted |

**One important next step:** before inserting these into the repository, we should compare their frontmatter and directory layout against the existing skill loader. I have deliberately avoided inventing executable metadata fields or Python interfaces.

The eight definitions are now drafted. The next stage is repository integration and validation, not redesigning the engine.
