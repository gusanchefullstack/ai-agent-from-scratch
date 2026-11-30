import asyncio

from litellm import acompletion


async def get_response(prompt: str) -> str:
    response = await acompletion(
        model="gpt-5-mini",
        messages=[{"role":"user", "content":prompt}]
    )
    return response.choices[0].message.content

prompts = [
    "What is 2 + 2",
    "What is the capital of Japan",
    "Who wrote Romeo and Juliet"
]

async def main():
    tasks = [get_response(p) for p in prompts]
    results = await asyncio.gather(*tasks)  # noqa: F704

    for prompt, result in zip(prompts, results):
        print(f"Q: {prompt}")
        print(f"A: {result}\n")

asyncio.run(main())