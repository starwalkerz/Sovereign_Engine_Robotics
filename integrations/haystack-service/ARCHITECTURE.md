# Architecture

```text
Sovereign harness
   | immutable SkillInput / ContextInput / TaskInput
   v
HaystackInterpreter (this integration)
   | OpenAI-compatible HTTP request
   v
External Hayhooks endpoint
   | routes to configured Haystack pipeline
   v
Haystack components / retrieval / model provider
   |
   v
JSON completion
   |
   v
HaystackInterpreter -> untrusted proposal -> Sovereign validator and policy gates
```

The package implements the harness interpreter boundary without importing Sovereign or Haystack packages. This keeps it independently installable and prevents the integration from becoming a core dependency.

## Provider composition

`InterpreterEnsemble` supports two explicit policies:

1. `primary_fallback`: invoke the primary provider; invoke the secondary only if the primary raises. It returns one provider's proposal unchanged.
2. `consensus`: invoke both providers and return the primary proposal only when their canonical JSON representations are identical. Otherwise raise `InterpreterDisagreement`.

No implicit proposal merge, action union, majority vote, or capability escalation is performed.

## Trust model

All provider output is untrusted. The wrapper validates transport and JSON shape only; it does not claim that a proposal is semantically correct or authorized. The host engine must continue to validate the proposal against its schema, evidence identifiers, active skill, capability policy, and execution state.
