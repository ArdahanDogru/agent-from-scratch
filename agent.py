import json
import os
import time
from datetime import datetime

from rich.console import Console
from rich.markdown import Markdown

from tools import calculator, tools

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 4000
STEP_LIMIT = 10

console = Console()

os.makedirs("logs", exist_ok=True)
log_path = f"logs/{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"


def log(entry):
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def run_agent(client, messages):
    """Keep calling the model until it stops asking for tools or hits the step limit."""
    step = 0
    while True:
        if step >= STEP_LIMIT:
            console.print(f"Step limit ({STEP_LIMIT}) reached, stopping.", style="red")
            break

        start = time.time()
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            tools=tools,
            messages=messages,
        )

        log({
            "step": step,
            "stop_reason": response.stop_reason,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
            "latency": time.time() - start,
            "content": [b.model_dump() for b in response.content],
        })

        for block in response.content:
            if block.type == "text":
                console.print(Markdown(block.text))
            elif block.type == "thinking" and block.thinking:
                console.print(block.thinking, style="dim")

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            break

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                if block.name == "calculator":
                    result = calculator(**block.input)
                log({"step": step, "tool": block.name, "input": block.input, "result": result})
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result),
                })
        messages.append({"role": "user", "content": tool_results})

        step += 1
