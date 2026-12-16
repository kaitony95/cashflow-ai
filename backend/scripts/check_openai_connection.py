import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"]
)

response = client.responses.create(
    model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
    input="Reply with exactly: API connection successful.",
    max_output_tokens=40,
)

print(response.output_text)
