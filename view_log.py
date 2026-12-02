import glob
import json
import sys

from rich.console import Console
from rich.markdown import Markdown

console = Console()


def pick_log_file():
    """Use the filename from the command line, or the newest log in logs/."""
    if len(sys.argv) > 1:
        return sys.argv[1]
    files = sorted(glob.glob("logs/*.jsonl"))
    if not files:
        console.print("No log files found in logs/.", style="red")
        sys.exit(1)
    return files[-1]


def show_api_entry(entry):
    console.print(
        f"\nStep {entry['step']}  "
        f"({entry['input_tokens']} in / {entry['output_tokens']} out, "
        f"{entry['latency']:.1f}s, stop: {entry['stop_reason']})",
        style="bold cyan",
        markup=False,
    )
    for block in entry["content"]:
        if block["type"] == "thinking":
            if block.get("thinking"):
                console.print(f"  thinking: {block['thinking']}", style="dim", markup=False)
        elif block["type"] == "text":
            console.print(Markdown(block["text"]))
        elif block["type"] == "tool_use":
            console.print(f"  wants: {block['name']}({block['input']})", style="yellow", markup=False)


def show_tool_entry(entry):
    console.print(
        f"  ran:   {entry['tool']}({entry['input']}) = {entry['result']}",
        style="green",
        markup=False,
    )


def main():
    path = pick_log_file()
    console.print(f"Run: {path}", style="bold", markup=False)

    calls = 0
    total_in = 0
    total_out = 0
    total_time = 0.0

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            entry = json.loads(line)
            if "tool" in entry:
                show_tool_entry(entry)
            else:
                show_api_entry(entry)
                calls += 1
                total_in += entry["input_tokens"]
                total_out += entry["output_tokens"]
                total_time += entry["latency"]

    console.print(
        f"\nTotal: {calls} API calls, {total_in} in / {total_out} out tokens, {total_time:.1f}s",
        style="bold magenta",
    )


if __name__ == "__main__":
    main()
