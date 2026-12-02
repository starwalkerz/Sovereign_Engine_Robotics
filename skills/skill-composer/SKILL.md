---
name: skill-composer
description: Construct task workflows by selecting and sequencing existing skills according to their contracts, dependencies, preconditions, postconditions and safety requirements.
---

# Skill Composer

## Purpose

Compose larger workflows from existing skill definitions.

The Skill Composer identifies compatible skills, establishes execution dependencies and constructs a proposed workflow.

It does not bypass skill validation, policy enforcement, authorization or actuator safety controls.

## Activation conditions

Activate when:
- A task requires multiple skills.
- No single available skill covers the complete task.
- A workflow must be adapted to a new task specification.
- An existing workflow requires restructuring.

## Inputs

- Task objective.
- Available skill catalogue.
- Skill definitions and versions.
- Input and output contracts.
- Preconditions and postconditions.
- Capability requirements.
- Dependency information.
- Safety and policy constraints.
- Relevant environmental survey.

## Outputs

A proposed composed workflow containing:

- Workflow identifier.
- Objective and scope.
- Selected skill identities and versions.
- Execution sequence or dependency graph.
- Input and output mappings.
- Preconditions and postconditions.
- Required capabilities.
- Expected intermediate results.
- Verification checkpoints.
- Failure and recovery branches.
- Unresolved dependencies.
- Resource requirements.
- Safety and authorization requirements.

## Procedure

1. Interpret the requested objective.
2. Identify the capabilities required.
3. Search the available skill catalogue.
4. Evaluate candidate skills against their contracts.
5. Exclude incompatible or untrusted skills unless explicitly permitted in a non-operational development context.
6. Identify dependencies between skills.
7. Construct the smallest sufficient workflow.
8. Verify that outputs satisfy downstream input requirements.
9. Identify conflicting preconditions and resource requirements.
10. Add verification checkpoints and failure branches.
11. Submit the workflow for independent validation and authorization.

## Preconditions

- The skill catalogue is available.
- Selected skill definitions are identifiable and versioned.
- Required contracts are available.

## Postconditions

- The proposed workflow is structurally defined.
- Dependencies are explicit.
- Contract compatibility is assessed.
- Missing capabilities and unresolved assumptions are reported.
- The workflow has not been executed merely because it was composed.

## Composition constraints

- Do not invent skills or capabilities.
- Do not assume that two skills are compatible because their descriptions sound similar.
- Do not bypass missing preconditions.
- Do not silently convert incompatible output types.
- Do not grant execution authority to a composed workflow.
- Do not bypass the kernel, policy engine, safety validator or actuator interfaces.
- Do not treat parallel execution as safe without evaluating shared resources and synchronization requirements.

## Failure handling

If composition is impossible:
- Identify the missing capability or incompatible contract.
- Return the partial workflow where useful.
- Identify which skill or capability would be needed.
- Do not fabricate a substitute.

## Verification

The proposed workflow must have:
- A traceable skill dependency graph.
- Explicit contract mappings.
- Identified resource conflicts.
- Defined verification checkpoints.
- Explicit failure handling.
- Independent authorization requirements.

## Dependencies

- Skill registry.
- Contract validation.
- Capability catalogue.
- Workflow planning.
- Policy and safety validation.

The Skill Composer proposes workflows; the kernel decides whether they may execute.