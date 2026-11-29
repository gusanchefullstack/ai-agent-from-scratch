# from dotenv import find_dotenv, load_dotenv
from litellm import completion

# load_dotenv(find_dotenv())

response1 = completion(
    model="gpt-5-mini",
    messages=[{"role":"user", "content":"My name is Gustavo"}]
)
print(response1.choices[0].message.content)

response2 = completion(
    model="gpt-5-mini",
    messages=[{"role":"user", "content":"What is my name"}]
)
print(response2.choices[0].message.content)