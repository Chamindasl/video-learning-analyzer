"""Extract key concepts from teaching video transcript using GPT-4o."""

import json
import time
from openai import AzureOpenAI
import config


def get_client() -> AzureOpenAI:
    return AzureOpenAI(
        azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
        api_key=config.AZURE_OPENAI_API_KEY,
        api_version=config.AZURE_OPENAI_API_VERSION,
    )


def _call_with_retry(fn, max_retries=5):
    """Call a function with exponential backoff on rate limit errors."""
    for attempt in range(max_retries):
        try:
            return fn()
        except Exception as e:
            if "429" in str(e) or "too_many_requests" in str(e):
                wait = 2 ** attempt * 10
                print(f"       Rate limited, waiting {wait}s (attempt {attempt + 1}/{max_retries})...")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError("Max retries exceeded due to rate limiting")


def extract_concepts(teaching_transcript: str) -> dict:
    """
    Extract key concepts and topics from a teaching video transcript.

    Args:
        teaching_transcript: Full text transcript of the teaching video.

    Returns:
        Dictionary with structured concepts:
        {
            "subject": "...",
            "main_topic": "...",
            "key_concepts": [
                {"name": "...", "explanation": "...", "importance": "high|medium|low"}
            ],
            "expected_points": ["..."]
        }
    """
    client = get_client()

    def _call():
        return client.chat.completions.create(
            model=config.AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an educational content analyzer. Extract the key concepts, "
                        "topics, and important points from the teaching transcript. "
                        "Return a JSON object with the following structure:\n"
                        "{\n"
                        '  "subject": "the broad subject area",\n'
                        '  "main_topic": "the specific topic being taught",\n'
                        '  "key_concepts": [\n'
                        '    {"name": "concept name", "explanation": "brief explanation", '
                        '"importance": "high|medium|low"}\n'
                        "  ],\n"
                        '  "expected_points": ["points a student should cover when explaining this topic"]\n'
                        "}\n"
                        "Be thorough — capture all concepts that a student should understand and be able to explain."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Extract key concepts from this teaching transcript:\n\n{teaching_transcript}",
                },
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )

    response = _call_with_retry(_call)
    return json.loads(response.choices[0].message.content)
