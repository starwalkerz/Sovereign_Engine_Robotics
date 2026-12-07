"""Illustrative wiring; the host application supplies a local interpreter if used."""

from sovereign_haystack import HaystackConfig, HaystackInterpreter, InterpreterEnsemble

haystack = HaystackInterpreter(client=HaystackConfig.from_env().create_client())

# To combine with the host's local OllamaInterpreter:
# combined = InterpreterEnsemble(local_interpreter, haystack, mode="consensus")
# Pass `haystack` or `combined` into the same interpreter slot used by the harness.
print(f"Configured external interpreter: {type(haystack).__name__}")
