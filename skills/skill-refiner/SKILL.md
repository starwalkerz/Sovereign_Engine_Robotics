---
name: skill-refiner
description: Analyze existing skill performance and propose evidence-based refinements while preserving safety constraints, contracts, provenance and approval boundaries.
---

# Skill Refiner

## Purpose

Improve existing skill definitions using execution evidence, observed failures, performance measurements and changes in operating conditions.

The Skill Refiner proposes modifications. It must not silently alter trusted operational skills.

## Activation conditions

Activate when:
- An existing skill repeatedly fails.
- Execution performance degrades.
- New evidence identifies an incorrect assumption.
- Operating conditions change.
- A skill owner requests a review.

## Inputs

- Existing skill definition and version.
- Execution history.
- Success and failure records.
- Relevant sensor and environment observations.
- Performance measurements.
- Existing validation results.
- Known safety constraints and contracts.

## Outputs

A refinement proposal containing:

- Original skill identity and version.
- Proposed new version.
- Reason for refinement.
- Evidence supporting the change.
- Exact proposed modifications.
- Expected benefits.
- Potential regressions.
- Affected preconditions and postconditions.
- Safety impact assessment.
- Required regression tests.
- Outstanding uncertainties.
- Approval requirements.

## Procedure

1. Identify the skill and its current version.
2. Review execution evidence and reported problems.
3. Distinguish isolated incidents from repeatable patterns.
4. Identify the precise source of the observed deficiency.
5. Determine whether the problem originates in the skill, environment, sensor data, execution conditions or another dependency.
6. Propose the smallest defensible modification.
7. Identify any changes to inputs, outputs, capabilities, dependencies or safety assumptions.
8. Compare the proposed definition against the original.
9. Define regression tests and acceptance criteria.
10. Submit the refinement proposal for validation and approval.

## Preconditions

- The original skill version is available.
- Relevant evidence can be identified.
- The proposed change has a specific justification.

## Postconditions

- A refinement proposal is produced.
- The original version remains intact.
- The proposed changes are traceable.
- No trusted skill is silently overwritten.

## Refinement constraints

- Prefer minimal modifications.
- Preserve existing contracts unless a separately approved change is required.
- Do not weaken safety constraints to improve task completion rates.
- Do not remove failure handling to conceal poor performance.
- Do not treat a higher success rate as sufficient proof of safety.
- Do not introduce undocumented dependencies.
- Do not assume that a refinement validated in simulation is validated on physical hardware.

## Failure handling

If the evidence does not justify a change:
- Retain the original skill.
- Document the unresolved issue.
- Identify additional evidence required.
- Do not manufacture a refinement merely to produce an output.

## Verification

A refinement proposal must include:
- A versioned comparison.
- A documented reason for each modification.
- Regression-test requirements.
- An assessment of safety implications.
- Evidence provenance.
- Explicit approval status.

## Dependencies

Optional:
- Skill versioning.
- Execution analytics.
- Test and simulation environments.
- Model-assisted analysis.

The Skill Refiner cannot authorize its own changes.