
import os
from functools import lru_cache
import json
from dotenv import load_dotenv
from groq import Groq


# Load environment variables from .env
load_dotenv()


@lru_cache(maxsize=1)
def get_groq_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from the .env file.")

    return Groq(api_key=api_key)



def generate_answer(
    context: str,
    question: str,
    history: list[dict[str, str]] | None = None
) -> str:

    client = get_groq_client()

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful document-based AI assistant. "
                "Answer questions using the provided document context "
                "and conversation history. Use conversation history "
                "to understand follow-up questions. However, use the "
                "document context as the source of factual answers. "
                "If the answer is not available in the context, "
                "clearly say that the information was not found "
                "in the uploaded documents. Do not invent facts."
            )
        }
    ]

    # Add previous conversation messages
    if history:
        for message in history:
            if message["role"] in ("user", "assistant"):
                messages.append({
                    "role": message["role"],
                    "content": message["content"]
                })

    # Add the current question and retrieved document context
    messages.append({
        "role": "user",
        "content": (
            f"Document context:\n{context}\n\n"
            f"Current question:\n{question}"
        )
    })

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,
        max_completion_tokens=512
    )

    answer = response.choices[0].message.content

    return answer or "I could not generate an answer."


def extract_booking_details(
    message: str,
    existing_data: dict | None = None
) -> dict:

    client = get_groq_client()

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    prompt = f"""
You are an interview booking assistant.

Extract the following information from the user's message:

1. name
2. email
3. interview_date
4. interview_time

Existing booking information:
{json.dumps(existing_data or {})}

New user message:
{message}

Rules:
- Keep previously collected information if the user does not change it.
- Extract only information explicitly provided by the user.
- Do not invent missing information.
- Date must use YYYY-MM-DD format.
- Time must use 24-hour HH:MM format.
- Return null for missing information.
- Return ONLY valid JSON.
- Use exactly these keys: name, email, interview_date, interview_time.

Example:
{{
    "name": "John Smith",
    "email": "john@example.com",
    "interview_date": "2026-12-25",
    "interview_time": "11:00"
}}
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You extract interview booking details "
                    "and return valid JSON only."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("The LLM returned an empty response.")

    try:
        details = json.loads(result)
    except json.JSONDecodeError as error:
        raise ValueError(
            "The LLM did not return valid JSON."
        ) from error

    required_keys = {
        "name",
        "email",
        "interview_date",
        "interview_time"
    }

    if not isinstance(details, dict) or set(details) != required_keys:
        raise ValueError("The LLM returned an invalid booking structure.")

    return details
