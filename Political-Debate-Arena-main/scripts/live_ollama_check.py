
import sys
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import (
    OLLAMA_URL,
    GOVERNMENT_MODEL,
    OPPOSITION_MODEL
)
from agents import DebateAgent


def main():
    print("1. Checking Ollama connection...")

    try:
        response = requests.get(
            f"{OLLAMA_URL.rstrip('/')}/api/tags",
            timeout=10
        )
        response.raise_for_status()

        installed_models = {
            item["name"]
            for item in response.json().get("models", [])
        }

    except requests.RequestException as error:
        print(f"FAILED: Ollama connection: {error}")
        sys.exit(1)

    print("Ollama is running.")

    tests = [
        ("Government", GOVERNMENT_MODEL, "government"),
        ("Opposition", OPPOSITION_MODEL, "opposition")
    ]

    for name, model, role in tests:
        print(f"\nTesting {name} model: {model}")

        if model not in installed_models:
            print(f"FAILED: Model {model} is not installed.")
            sys.exit(1)

        try:
            agent = DebateAgent(name, model, role)

            answer = agent.respond(
                "Introduce your position in this political debate."
            )

            if not answer.strip():
                raise RuntimeError("Empty response received.")

            print(f"PASSED: {name} generated a response.")

        except Exception as error:
            print(f"FAILED: {name}: {error}")
            sys.exit(1)

    print("\nLIVE OLLAMA CHECK PASSED.")
    print("Both real local models responded successfully.")


if __name__ == "__main__":
    main()
