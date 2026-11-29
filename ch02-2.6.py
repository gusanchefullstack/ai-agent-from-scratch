from litellm import completion

messages = []

messages.append({"role":"user", "content":"My name is Gustavo"})
response1 = completion(
    model="gpt-5-mini",
    messages=messages
)
assistant_message1=response1.choices[0].message.content
messages.append({"role":"assistant", "content":assistant_message1})
print(assistant_message1)

messages.append({"role":"user", "content":"What is my name"})
response2 = completion(
    model="gpt-5-mini",
    messages=messages
)
assistant_message2=response2.choices[0].message.content
print(assistant_message2)