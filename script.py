import anthropic
import json
import os
import time
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from datetime import datetime


log_path = f"logs/{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
load_dotenv()

client = anthropic.Anthropic()
console = Console() 
os.makedirs("logs", exist_ok=True)


def log(entry):
	with open(log_path, "a") as f:
		f.write(json.dumps(entry) + "\n")

def calculator(operation, a, b):
	if operation == "*":
		return a * b
	elif operation == "-":
		return a - b
	elif operation == "+":
		return a + b
	elif operation == "/":
		return a / b

tools = [
{
    "name": "calculator",
    "description": "takes two numeric inputs, represented by variables a and b, and returns the result of the mathematical opration done with them. Operations can be multiplication, division, addition, and subtraction. Use this tool for any arithmetic operation instead of calculating yourself.",       # what it does and when to use it
    "input_schema": {
        "type": "object",
        "properties": {
		"operation": {
			"type": "string",
			"enum": ["+", "-", "*", "/"],
			"description": "the type of mathematical operations to be applied between a and b, the numeric values."
		},

		"a":{
			"type": "number",
			"description": "the first numeric value for which with the operation along with the second numeric value will be applied to."
		},

		"b":{
			"type": "number",
			"description": "the second numeric value that is applied to the first numeric value with the operation."
		}
	},
        "required": [ "operation", "a", "b"]
    },
}
]


messages = []
while True: 
	userMsg = input(">")
	if userMsg.lower() == 'quit':
		print("Exiting the loop. Goodbye!")
		break 

	messages.append({"role": "user", "content": userMsg})
	stepCount = 0
	while True:
		start = time.time()
		response = client.messages.create(
			model="claude-haiku-5-5",
			max_tokens=4000,
			tools=tools,
			messages=messages,
		)

		entry = {
			"step": stepCount,
			"stop_reason": response.stop_reason,
			"input_tokens": response.usage.input_tokens,
			"output_tokens": response.usage.output_tokens,
			"latency": time.time() - start,
			"content": [b.model_dump() for b in response.content],
		}

		log(entry)
		
		for block in response.content:
			if block.type == "text":
				console.print(Markdown(block.text))
			elif block.type == "thinking":
				console.print(block.thinking, style="dim")
		messages.append({"role": "assistant", "content": response.content})
		
		if response.stop_reason != "tool_use":
			break

		tool_results = []
		for block in response.content:
			if block.type == "tool_use":
				result = calculator(**block.input)
				tool_results.append({
					"type": "tool_result",
					"tool_use_id": block.id,
					"content": str(result),
				})
		messages.append({"role": "user", "content": tool_results})
		log({"step": stepCount, "tool": block.name, "input": block.input, "result": result})
		stepCount += 1
		if stepCount > 10 
			console.print("Step limit reached, stopping.", style="red")
			break


