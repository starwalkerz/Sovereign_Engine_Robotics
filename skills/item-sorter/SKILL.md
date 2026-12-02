---
name: item-sorter
description: Identify, classify, select, pick and place items into designated sorting destinations using approved perception and manipulation capabilities.
---

# Item Sorter

## Purpose

Perform structured item-sorting tasks.

The skill uses environmental observations and approved manipulation capabilities to identify items, determine their intended destinations and carry out authorized sorting operations.

## Activation conditions

Activate when:
- A sorting task is requested.
- Items must be separated by type, identity, destination or another defined property.
- A configured sorting station is available.

## Inputs

- Sorting objective.
- Classification criteria.
- Destination definitions.
- Environment survey.
- Available object and grasp observations.
- Approved manipulation capabilities.
- Handling restrictions.
- Required completion criteria.

## Outputs

- Identified items.
- Classification results and confidence.
- Item-to-destination assignments.
- Completed placement records.
- Unsorted or rejected items.
- Failed manipulation attempts.
- Verification evidence.
- Final task status.

## Procedure

1. Obtain a current environment survey.
2. Identify visible candidate items.
3. Classify each item against the supplied criteria.
4. Identify ambiguous, damaged or unrecognized items.
5. Determine the intended destination for each classified item.
6. Verify that the destination is valid and available.
7. Request an authorized manipulation plan.
8. Execute only approved pick-and-place operations.
9. Verify the resulting placement using available observations.
10. Record the outcome and unresolved items.

## Preconditions

- Sorting criteria are defined.
- Destinations are identifiable.
- Required perception and manipulation capabilities are available.
- Handling restrictions are known.

## Postconditions

- Every processed item has a recorded classification or rejection status.
- Placement outcomes are verified where possible.
- Uncertain items remain unprocessed or are directed to an approved exception area.
- All actions are traceable.

## Safety constraints

- Do not manipulate unidentified items when identification is required for safe handling.
- Do not assume an object is graspable merely because it is detected.
- Do not place items into occupied or unverified destinations.
- Respect force, speed, payload and workspace constraints.
- Do not handle hazardous or restricted objects without explicit authorization and suitable procedures.

## Failure handling

If classification, grasping or placement fails:
- Stop the affected operation.
- Record the failure.
- Reassess the object and environment.
- Avoid repeated blind manipulation attempts.
- Escalate unresolved cases.

## Verification

Completion requires:
- Destination assignment records.
- Placement verification or an explicit unverified status.
- A record of exceptions.
- A final accounting of processed and unprocessed items.

## Dependencies

Optional:
- Object detection.
- Image classification.
- Depth estimation.
- Grasp planning.
- Robotic arm or gripper.
- Conveyor or sorting station.
- Barcode or identifier reader.