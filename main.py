import uuid
from pathlib import Path

import langwatch
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

langwatch.setup()

from agent import create_agent


@langwatch.trace(name="InField Agent Turn")
def handle_turn(agent, user_input: str, thread_id: str):
    langwatch.get_current_trace().update(metadata={
        "thread_id": thread_id,
    })
    result = agent(user_input)
    return result.message["content"][-1]["text"]


def main():
    agent = create_agent()
    thread_id = str(uuid.uuid4())

    print("=== InField Agent (Strands) ===")
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            break

        response = handle_turn(agent, user_input, thread_id)
        print(f"\nAgent: {response}\n")


if __name__ == "__main__":
    main()
