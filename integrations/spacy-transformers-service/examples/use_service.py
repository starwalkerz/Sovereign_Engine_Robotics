from sovereign_spacy_transformers import SpaCyTransformersConfig

client = SpaCyTransformersConfig.from_env().create_client()
result = client.encode(
    "Transformer representations can support downstream NLP components.",
    outputs=["tokens", "wordpieces", "alignment", "last_hidden_state"],
)
print(result["model"])
print(result["outputs"].keys())
