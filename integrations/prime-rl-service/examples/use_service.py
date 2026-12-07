from sovereign_prime_rl import PrimeRLConfig

client = PrimeRLConfig.from_env().create_client()
response = client.chat_completions(
    [{"role": "user", "content": "Produce a short, structured proposal."}],
    temperature=0.2,
    max_tokens=256,
)
print(response["choices"][0]["message"]["content"])
