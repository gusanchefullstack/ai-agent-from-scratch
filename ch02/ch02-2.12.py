import asyncio

from datasets import load_dataset  # type: ignore[import-untyped]
from dotenv import load_dotenv
from litellm import acompletion
from pydantic import BaseModel
from tqdm.asyncio import tqdm_asyncio

load_dotenv()
level_1_problems = load_dataset("gaia-benchmark/GAIA", "2023_level1", split="validation")
print(f"Number of level 1 problems: {len(level_1_problems)}")

# System prompt for GAIA evaluation
gaia_prompt = """You are a general AI assistant. I will ask you a question.
First, determine if you can solve this problem with your current capabilities and set "is_solvable" accordingly.
If you can solve it, set "is_solvable" to true and provide your answer in "final_answer".
If you cannot solve it, set "is_solvable" to false and explain why in "unsolvable_reason".
Your final answer should be a number OR as few words as possible OR a comma-separated list of numbers and/or strings.
If you are asked for a number, don't use a comma to write your number neither use units such as $ or percent sign unless specified otherwise.
If you are asked for a string, don't use articles, neither abbreviations (e.g., for cities), and write the digits in plain text unless specified otherwise.
If you are asked for a comma-separated list, apply the above rules depending on whether the element is a number or a string."""

class GaiaOutput(BaseModel):
    is_solvable: bool
    unsolvable_reason: str = ""
    final_answer: str = ""

PROVIDER_SEMAPHORES = {
    "openai": asyncio.Semaphore(10),
    "anthropic": asyncio.Semaphore(5),
}

def is_correct(prediction: str | None, answer: str) -> bool:
    """Check exact match between prediction and answer (case-insensitive)."""
    if prediction is None:
        return False
    return prediction.strip().lower() == answer.strip().lower()

def get_provider(model:str ) -> str:
    """Extract provider name from model string"""
    return "anthropic" if model.startswith("claude") else "openai"

async def solve_problem(model: str, question: str) -> GaiaOutput:
    """Solve a single problem and return an structured output."""
    provider = get_provider(model)

    async with PROVIDER_SEMAPHORES[provider]:
        response = await acompletion(
            model=model,
            messages=[
                {"role":"system", "content":gaia_prompt},
                {"role":"user", "content":question}
            ],
            response_format=GaiaOutput,
            num_retries=2
        )

        finish_reason = response.choices[0].finish_reason
        content = response.choices[0].message.content

        if finish_reason == "refusal" or content is None:
            return GaiaOutput(
                is_solvable=False,
                unsolvable_reason=f"Model refused to answer (finish_reason:{finish_reason})",
                final_answer = ""
            )
        return GaiaOutput.model_validate_json(content)

async def evaluate_gaia_agent_single(problem: dict, model: str, tools: list) -> dict:
    """Evaluate one problem using the full Agent loop and optional tools."""
    from scratch_agents.agent import Agent
    from scratch_agents.llm import LlmClient

    try:
        agent = Agent(
            model=LlmClient(model=model),
            tools=tools,
            instructions=gaia_prompt,
            output_type=GaiaOutput,
            max_steps=15,
        )
        result = await agent.run(problem["Question"])
        output = result.output
        if output is None:
            return {
                "task_id": problem["task_id"],
                "model": model,
                "correct": False,
                "is_solvable": None,
                "prediction": None,
                "answer": problem["Final answer"],
                "error": "Agent did not return a final GaiaOutput",
                "steps": result.context.current_step,
            }
        if not isinstance(output, GaiaOutput):
            output = GaiaOutput.model_validate(output)

        return {
            "task_id": problem["task_id"],
            "model": model,
            "correct": is_correct(output.final_answer, problem["Final answer"]),
            "is_solvable": output.is_solvable,
            "prediction": output.final_answer,
            "answer": problem["Final answer"],
            "unsolvable_reason": output.unsolvable_reason,
            "steps": result.context.current_step,
        }
    except Exception as e:  # noqa: BLE001
        return {
            "task_id": problem["task_id"],
            "model": model,
            "correct": False,
            "is_solvable": None,
            "prediction": None,
            "answer": problem["Final answer"],
            "error": str(e),
        }


async def evaluate_gaia_single(problem: dict, model: str) -> dict:
    """Evaluate a single problem-model pair and return result."""
    try:
        output = await solve_problem(model, problem["Question"])
        return {
            "task_id": problem["task_id"],
            "model": model,
            "correct": is_correct(output.final_answer, problem["Final answer"]),
            "is_solvable": output.is_solvable,
            "prediction": output.final_answer,
            "answer": problem["Final answer"],
            "unsolvable_reason": output.unsolvable_reason,
        }
    except Exception as e:  # noqa: BLE001
        return {
            "task_id": problem["task_id"],
            "model": model,
            "correct": False,
            "is_solvable": None,
            "prediction": None,
            "answer": problem["Final answer"],
            "error": str(e),
        }

async def run_experiment(
    problems: list[dict],
    models: list[str],
    tools: list | None = None,
) -> dict[str, list]:
    """Evaluate all models on all problems."""
    if tools is None:
        tasks = [
            evaluate_gaia_single(problem, model)
            for problem in problems
            for model in models
        ]
    else:
        tasks = [
            evaluate_gaia_agent_single(problem, model, tools)
            for problem in problems
            for model in models
        ]

    all_results = await tqdm_asyncio.gather(*tasks)

    # Group results by model
    results: dict[str, list[dict]] = {model: [] for model in models}
    for result in all_results:
        results[result["model"]].append(result)

    return results


MODELS = [
    "gpt-6-luna",
    "gpt-5.4-mini-2026-03-17",
    "gpt-5.5-2026-04-23",
    "claude-sonnet-4-6",
    "claude-haiku-5-5",
]

async def main() -> dict[str, list]:
    subset = level_1_problems.select(range(10))
    return await run_experiment(subset, MODELS)
    


if __name__ == "__main__":
    results = asyncio.run(main())
    for model, model_results in results.items():
        correct = sum(1 for r in model_results if r["correct"])
        solvable = sum(1 for r in model_results if r.get("is_solvable"))
        total = len(model_results)
        print(f"{model}: {correct}/{total} correct , {solvable}/{total} judged solvable")

        for r in model_results:
            if r.get("error"):
                print(f"  error: {r['error'][:200]}")
