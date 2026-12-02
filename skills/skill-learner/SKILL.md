---
name: skill-learner
description: Derive candidate reusable robot skills from observed task execution, demonstrations, sensor evidence and verified outcomes without automatically granting operational trust.
---

# Skill Learner

## Purpose

Convert observed experience into candidate reusable skill definitions.

The Skill Learner identifies repeatable task structures, relevant conditions, required capabilities, expected outcomes and known failure modes.

It produces proposals. It does not independently approve, install or execute newly learned operational skills.

## Activation conditions

Activate when:
- A task has been completed and its execution evidence is available.
- A demonstration or recorded workflow is supplied.
- Repeated successful or unsuccessful execution patterns are detected.
- An authorized process requests candidate skill extraction.

## Inputs

- Task description.
- Execution history.
- Sensor observations and timestamps.
- Action and event records.
- Preconditions and environmental context.
- Execution outcomes.
- Verification evidence.
- Relevant existing skill definitions.

## Outputs

A candidate skill package containing:

- Proposed skill name and description.
- Intended purpose and scope.
- Activation conditions.
- Required inputs.
- Expected outputs.
- Preconditions.
- Proposed execution procedure.
- Postconditions.
- Required capabilities.
- Dependencies.
- Safety constraints.
- Observed success conditions.
- Known failure modes.
- Evidence provenance.
- Confidence and unresolved uncertainties.
- Differences from existing skills.

## Procedure

1. Identify the task or demonstrated behaviour being examined.
2. Collect the associated execution records and evidence.
3. Separate observations, decisions, proposed actions and actual outcomes.
4. Identify repeatable sequences and relevant environmental conditions.
5. Determine which conditions appear necessary for successful execution.
6. Identify failure cases and deviations.
7. Distinguish generalizable behaviour from task-specific details.
8. Compare the candidate with existing skills.
9. Draft the candidate skill definition.
10. Attach supporting evidence and unresolved uncertainties.
11. Submit the candidate for validation and approval.

## Preconditions

- There is sufficient execution evidence to support the proposed abstraction.
- The source of the evidence is identifiable.
- Relevant failures and incomplete executions are not discarded.

## Postconditions

- A candidate skill definition is produced or the learning attempt is rejected as insufficient.
- Evidence is traceable.
- Assumptions are explicitly identified.
- The candidate remains untrusted until separately validated and approved.

## Learning constraints

- One successful execution does not establish general reliability.
- Correlation does not establish causation.
- A successful outcome does not prove that every intermediate action was safe.
- Failed executions must remain available for analysis.
- Do not invent missing preconditions or capabilities.
- Do not silently rewrite an existing trusted skill.
- Do not automatically publish or activate learned skills.

## Failure handling

If evidence is incomplete or contradictory:

1. Identify the missing or conflicting evidence.
2. Reduce the scope of the proposed skill where possible.
3. Mark unsupported assumptions.
4. Request additional demonstrations or observations.
5. Reject the candidate if no defensible abstraction can be produced.

## Verification

A candidate is suitable for review when:
- Its purpose and scope are clear.
- Preconditions and postconditions are specified.
- Its required capabilities are identified.
- Its supporting evidence is traceable.
- Known failure cases are documented.
- Its untrusted status is explicit.

## Dependencies

Optional:
- Execution-history storage.
- Event and evidence records.
- Demonstration recordings.
- Statistical analysis.
- Machine-learning models.
- LLM-based skill proposal.

Model-based learning is optional. Deterministic evidence extraction must remain possible without a configured model provider.