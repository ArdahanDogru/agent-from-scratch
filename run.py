import anthropic
from dotenv import load_dotenv

from agent import log, run_agent


def main():
    load_dotenv()
    client = anthropic.Anthropic()
    messages = []

    while True:
        user_msg = input("> ")
        if user_msg.lower() == "quit":
            print("Goodbye!")
            break

        log({"user": user_msg})
        messages.append({"role": "user", "content": user_msg})
        run_agent(client, messages)


if __name__ == "__main__":
    main()
