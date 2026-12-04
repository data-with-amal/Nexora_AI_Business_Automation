
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# Load .env from the main project folder
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# Initialize Groq client
api_key = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
) if api_key else None

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


def analyze_enquiry(name, business_type, message):

    if client is None:
        raise ValueError("Groq API key is missing. Check your .env file.")

    prompt = f"""
    You are an AI business assistant.

    Analyze this customer enquiry.

    Customer name: {name}
    Business type: {business_type}
    Message: {message}

    Return a JSON object with these fields:

    {{
        "intent": "Customer requirement",
        "lead_temperature": "Hot, Warm or Cold",
        "summary": "Short enquiry summary",
        "recommended_reply": "Professional customer response",
        "follow_up_days": 3
    }}

    Rules:
    - Hot: Strong buying intent or urgent requirement.
    - Warm: Interested but needs more information.
    - Cold: General enquiry without clear buying intent.
    - Do not invent customer information.
    - Return valid JSON only.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    return json.loads(result)
