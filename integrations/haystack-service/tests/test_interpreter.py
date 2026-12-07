import json
from types import SimpleNamespace

from sovereign_haystack import HaystackInterpreter


class FakeClient:
    def __init__(self, result):
        self.result = result
        self.messages = None

    def chat(self, *, messages):
        self.messages = messages
        return json.dumps(self.result)


def test_interpreter_passes_harness_scope_and_returns_untrusted_object():
    client = FakeClient({"schema_version": "sovereign-proposal-v1", "disposition": "needs_information"})
    interpreter = HaystackInterpreter(client=client)
    skill = SimpleNamespace(
        domain_id="robotics", domain_description="robotics tasks", skill_id="inspect",
        version="1", instructions="Inspect only", allowed_action_types=("report",),
        max_actions=2, max_claims=3,
    )
    context = SimpleNamespace(
        execution_id="exec-1", state_revision=4, state_hash="abc", evidence_ids=("ev-1",),
        payload={"active": True},
    )
    language = SimpleNamespace(input_language="en", response_language="en", target_language="en", prompt_instruction=lambda: "Respond in English.")
    task = SimpleNamespace(task_id="task-1", objective="Inspect item", input_data={"item": "A"}, language=language)

    result = interpreter.interpret(skill, context, task)
    assert result["disposition"] == "needs_information"
    sent = json.loads(client.messages[1]["content"])
    assert sent["domain"]["id"] == "robotics"
    assert sent["context"]["evidence_ids"] == ["ev-1"]
    assert sent["skill"]["allowed_action_types"] == ["report"]
