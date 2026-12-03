from litellm import completion

response = completion(
    model="gpt-5-mini",
    messages=[{"role":"user", "content":"Hello"}]
)
response = completion(
    model="claude-sonnet-5-5",
    messages=[{"role":"user", "content":"Hello"}]
)