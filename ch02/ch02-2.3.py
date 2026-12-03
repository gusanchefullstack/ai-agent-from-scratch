from anthropic import Anthropic
from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

load_dotenv(find_dotenv())

client = OpenAI()

response = client.chat.completions.create(
    model="gpt-5-mini",
    messages=[
        {"role":"system", "content": "You are a helpful assistant"},
        {"role":"user", "content": "What is the capital of Colombia?"}
    ]
)
print(response.choices[0].message.content)


other_client = Anthropic()
other_response = other_client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    messages=[
        {"role":"user", "content":"What is the capital of California"}
    ]
)

print(other_response.content[0].text)
# print("".join(b.text for b in other_response.content if b.type == "text"))
