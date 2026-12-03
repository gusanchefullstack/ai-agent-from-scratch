import asyncio

from litellm import acompletion

semaphore = asyncio.Semaphore(10)

async def call_llm(prompt: str) -> str:
    async with semaphore:
        response = await acompletion(
            model="gpt-5-mini",
            messages=[{"role":"user", "content":prompt}]
        )
        return response.choices[0].message.content


async def main():
    prompts = [f"What is {i} + {i}?" for i in range(110)]
    tasks = [call_llm(p) for p in prompts]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    for prompt, result in zip(prompts, results):
        print(f"Q: {prompt}")
        print(f"A: {result}\n")

asyncio.run(main())