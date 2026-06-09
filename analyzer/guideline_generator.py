"""Generate guidelines for students before they record their explanation video."""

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


def generate_guidelines(teaching_concepts: dict) -> str:
    """
    Generate student-facing guidelines based on extracted teaching concepts.
    Tells the student what they should cover in their explanation video.

    Args:
        teaching_concepts: Structured concepts from concept_extractor.

    Returns:
        Formatted guidelines text for the student.
    """
    client = get_client()

    def _call():
        return client.chat.completions.create(
            model=config.AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a helpful teaching assistant. Based on the key concepts extracted "
                        "from a teaching video, generate clear and encouraging guidelines for a student "
                        "who needs to record their own explanation video on the same topic.\n\n"
                        "The guidelines should:\n"
                        "- Clearly state what topic the student should explain\n"
                        "- List the key points they MUST cover\n"
                        "- Suggest a logical order for explaining the concepts\n"
                        "- Give tips on how to demonstrate understanding (use examples, analogies)\n"
                        "- Mention the expected depth/detail for each concept\n"
                        "- Be encouraging and constructive in tone\n"
                        "- Include a rough time estimate for the video\n\n"
                        "Format the output as a clear, readable guide the student can reference before recording."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Generate student guidelines based on these teaching concepts:\n\n{json.dumps(teaching_concepts, indent=2)}",
                },
            ],
            temperature=0.4,
        )

    response = _call_with_retry(_call)
    return response.choices[0].message.content


def format_guidelines(guidelines_text: str, teaching_concepts: dict) -> str:
    """Wrap guidelines with header and checklist."""
    topic = teaching_concepts.get("main_topic", "Unknown Topic")
    concepts = teaching_concepts.get("key_concepts", [])

    lines = []
    lines.append("=" * 60)
    lines.append(f"  STUDENT GUIDELINES — {topic}")
    lines.append("=" * 60)
    lines.append("")
    lines.append(guidelines_text)
    lines.append("")
    lines.append("-" * 60)
    lines.append("  CHECKLIST — Make sure you cover:")
    lines.append("-" * 60)
    for c in concepts:
        importance = c.get("importance", "medium")
        marker = "!!!" if importance == "high" else "! " if importance == "medium" else "  "
        lines.append(f"  [ ] {marker} {c['name']}")
    lines.append("")
    lines.append("  !!! = Must cover   ! = Should cover   (blank) = Nice to have")
    lines.append("=" * 60)

    return "\n".join(lines)
