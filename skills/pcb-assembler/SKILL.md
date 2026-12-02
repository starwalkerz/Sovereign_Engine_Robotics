---
name: pcb-assembler
description: Prepare and perform controlled PCB component placement and assembly using verified board layouts, component identification, precision manipulation and independent quality checks.
---

# PCB Assembler

## Purpose

Support the controlled assembly of printed circuit boards.

The skill coordinates board inspection, component identification, placement planning and assembly verification. It must operate within explicitly defined equipment and process limits.

## Activation conditions

Activate when:
- A PCB assembly task is requested.
- A board layout and component specification are available.
- Compatible assembly equipment and approved procedures are available.

## Inputs

- PCB design files or verified assembly documentation.
- Board revision and identity.
- Bill of materials.
- Component identities and package specifications.
- Component orientation and placement data.
- Equipment capabilities.
- Tooling and process specifications.
- Inspection criteria.

## Outputs

- Board and revision identification.
- Component verification results.
- Placement plan.
- Placement execution records.
- Assembly exceptions.
- Inspection and verification results.
- Completion report.

## Procedure

1. Verify the PCB identity and revision.
2. Load the authorized board layout and assembly documentation.
3. Verify the bill of materials against the task specification.
4. Identify components and verify their identity and orientation.
5. Inspect the board and available assembly workspace.
6. Check equipment compatibility and calibration status.
7. Generate a placement sequence.
8. Validate the sequence against workspace, precision and process constraints.
9. Submit the plan for authorization.
10. Execute approved placement operations.
11. Verify component position and orientation.
12. Record deviations and incomplete operations.
13. Produce an assembly report.

## Preconditions

- Board revision is confirmed.
- Component specifications are available.
- Placement data is consistent with the board revision.
- Required equipment is available and within calibration requirements.
- Process limits are defined.

## Postconditions

- Executed placements are recorded.
- Deviations are identified.
- Unverified components are not represented as successfully assembled.
- Board identity and revision remain traceable.

## Safety and process constraints

- Never substitute components without authorization.
- Never infer polarity or orientation from appearance alone when authoritative documentation is available.
- Do not exceed specified placement forces or equipment limits.
- Do not execute soldering, heating or electrical testing without appropriate approved procedures.
- Treat damaged, unidentified or mismatched components as exceptions.
- Do not claim electrical functionality based solely on successful physical placement.

## Failure handling

If a component is missing, mismatched, damaged or incorrectly oriented:
- Stop the affected placement.
- Record the discrepancy.
- Preserve board and component traceability.
- Request correction or operator review.
- Do not silently substitute another component.

## Verification

Assembly verification may include:
- Component identity.
- Position and orientation.
- Placement tolerances.
- Visual inspection.
- Automated optical inspection.
- Electrical testing, where separately authorized.

Physical assembly and electrical functionality are distinct verification outcomes.

## Dependencies

Optional:
- CAD and PCB layout readers.
- BOM parsers.
- Machine vision.
- Precision positioning.
- Component feeders.
- Pick-and-place equipment.
- Automated optical inspection.
- Soldering equipment and validated process controls.