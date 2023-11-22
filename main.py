import os
from dotenv import load_dotenv


def generate(openai_key: str):
    print("Using openAI Key: " + openai_key)
    print("Generating...")

    print("Generated!")


if __name__ == "__main__":
    load_dotenv()
    openai_key = os.getenv("OPENAI_KEY")
    generate(openai_key)
