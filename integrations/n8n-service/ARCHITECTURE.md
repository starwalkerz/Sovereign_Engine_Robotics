# Architecture

## External-service boundary

`sovereign_n8n` is a standard-library HTTP client. It has no imports from Sovereign core or n8n. It communicates with two externally configured interfaces:

1. n8n public REST API at the configured `/api/v1` base for workflow metadata and execution inspection.
2. An explicitly configured production Webhook URL for invocation.

No private editor `/rest` endpoint is used. No local n8n process is started or managed.

## Invocation model

`WorkflowRegistry` maps trusted workflow IDs to immutable `WorkflowContract` records. A contract contains a webhook path, required input keys, required output keys, and a payload byte limit. `execute_workflow` refuses IDs not present in the registry, validates the payload shape at the declared boundary, and constructs the URL from the operator-configured webhook base plus the contract path. It rejects absolute URLs, query/fragment injection, and parent path traversal.

The workflow ID is intentionally not assumed to be the webhook path or webhook identifier. n8n's public REST API does not provide a generic arbitrary workflow execution endpoint in the adapter's contract; a Webhook trigger is the explicit invocation interface.

## Authority and state

The adapter returns external responses and execution records only. It does not write Sovereign persistence, authorize actions, mutate workflows, or assert business completion. The calling Sovereign component must perform policy checks before invocation and validate/reconcile outcomes afterward. An ambiguous timeout is an unknown external outcome, not proof that the workflow did not run.

## Dependencies

Python standard library only. n8n and its runtime, database, nodes, credentials, and workflow dependencies remain entirely external.
