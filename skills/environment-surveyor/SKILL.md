---
name: environment-surveyor
description: Survey a robot's operating environment, identify relevant objects, obstacles, surfaces, spatial relationships, hazards and uncertainties, and produce a structured environment assessment before task execution.
---

# Environment Surveyor

## Purpose

Build a structured representation of the robot's observable operating environment.

The Environment Surveyor provides situational awareness to other skills. It does not independently authorize movement, manipulate objects or override safety constraints.

## Activation conditions

Activate when:
- A task requires knowledge of the surrounding environment.
- The robot enters an unfamiliar or changed environment.
- A previous survey is stale or no longer reliable.
- Another skill requests environmental information.

## Inputs

- Available sensor observations.
- Sensor identities and calibration information.
- Robot pose and coordinate-frame information, when available.
- Survey area or task-relevant region.
- Existing environment observations, if available.
- Required confidence or resolution.

## Outputs

Produce a structured survey containing:

- Observation timestamp.
- Coordinate frame and spatial reference.
- Detected objects and estimated locations.
- Object classifications and confidence.
- Obstacles and potentially hazardous regions.
- Surfaces, boundaries and traversable areas.
- Relevant spatial relationships.
- Sensor availability and data quality.
- Unknown or occluded regions.
- Contradictions between observations.
- Recommended additional observations.

## Procedure

1. Confirm which sensors are available and whether their status is valid.
2. Establish the coordinate frame and observation timestamp.
3. Collect the observations permitted by the active execution context.
4. Identify relevant objects, surfaces, boundaries and obstacles.
5. Estimate spatial relationships without presenting uncertain estimates as facts.
6. Compare observations from different sensors where possible.
7. Identify blind spots, occlusions, conflicting observations and stale data.
8. Construct the structured environment survey.
9. Report confidence and unresolved uncertainty.
10. Return the survey to the requesting workflow.

## Preconditions

- At least one relevant observation source is available.
- Sensor data can be associated with an identifiable source.
- Coordinate-frame assumptions are documented or explicitly marked unknown.

## Postconditions

- Every reported observation has provenance.
- Uncertainty is represented explicitly.
- Missing information is not silently replaced with fabricated estimates.
- The survey is timestamped.
- No actuator command has been issued.

## Safety constraints

- Never infer that an unobserved region is clear.
- Never interpret object classification as proof that an object is safe to manipulate.
- Never treat an estimated obstacle-free path as an authorized movement command.
- Never suppress contradictory sensor observations.
- Do not use stale observations as current environmental truth.
- Do not modify safety limits or actuator permissions.

## Failure handling

If sensor data is unavailable, invalid, contradictory or insufficient:

1. Identify the affected observation.
2. Record the failure and its source.
3. Mark the relevant region or classification as uncertain.
4. Request additional observations where appropriate.
5. Return a partial survey if useful.
6. Do not silently substitute synthetic observations.

## Verification

A survey is considered complete only when:
- Its observation sources are identified.
- Its coordinate-frame assumptions are explicit.
- Its uncertainty is represented.
- Its timestamp and data quality are recorded.
- Its output conforms to the requesting workflow's contract.

## Dependencies

Optional:
- RGB cameras.
- Depth cameras.
- LiDAR.
- IMU.
- Localization and mapping systems.
- Object detection and segmentation models.

No specific sensor vendor or model provider is mandatory.