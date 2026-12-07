"""Example: call a separately deployed spaCy-backed HTTP service."""
from sovereign_spacy import SpaCyServiceConfig

client = SpaCyServiceConfig.from_env().create_client()
result = client.analyze(
    "Ada Lovelace wrote notes in London.",
    tasks=["entities", "sentences", "pos"],
    request_id="example-001",
)
print(result["results"])
