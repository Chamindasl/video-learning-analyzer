"""Compare student explanation against teaching concepts using GPT-4o."""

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


def compare_explanation(
    student_transcript: str,
    teaching_concepts: dict,
    previous_feedback: str = None,
) -> dict:
    """
    Compare student's explanation against the teaching concepts.

    Args:
        student_transcript: Full text of student's explanation.
        teaching_concepts: Structured concepts from concept_extractor.
        previous_feedback: Feedback from a previous attempt (for iterative improvement).

    Returns:
        Dictionary with comparison results:
        {
            "overall_score": 0-100,
            "concepts_covered": [...],
            "concepts_missed": [...],
            "concepts_incorrect": [...],
            "strengths": [...],
            "improvement_suggestions": [...],
            "specific_actions": [...]
        }
    """
    client = get_client()

    context = ""
    if previous_feedback:
        context = (
            f"\n\nThis is a resubmission. Previous feedback was:\n{previous_feedback}\n"
            "Evaluate whether the student has improved based on the prior suggestions."
        )

    def _call():
        return client.chat.completions.create(
            model=config.AZURE_OPENAI_DEPLOYMENT,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an educational assessment expert. Compare a student's explanation "
                    "against the expected key concepts from a teaching video. "
                    "Evaluate content accuracy — did the student correctly explain the concepts?\n\n"
                    "Return a JSON object:\n"
                    "{\n"
                    '  "overall_score": <0-100 accuracy score>,\n'
                    '  "concepts_covered": [{"name": "...", "quality": "excellent|good|partial|poor", "notes": "..."}],\n'
                    '  "concepts_missed": [{"name": "...", "importance": "high|medium|low"}],\n'
                    '  "concepts_incorrect": [{"name": "...", "student_said": "...", "correct_explanation": "..."}],\n'
                    '  "strengths": ["what the student did well"],\n'
                    '  "improvement_suggestions": ["specific, actionable suggestions"],\n'
                    '  "specific_actions": ["concrete steps to improve for next attempt"]\n'
                    "}\n"
                    "Be constructive and specific in suggestions."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Teaching concepts to evaluate against:\n{json.dumps(teaching_concepts, indent=2)}\n\n"
                    f"Student's explanation transcript:\n{student_transcript}"
                    f"{context}"
                ),
            },
        ],
        temperature=0.3,
        response_format={"type": "json_object"},
        )

    response = _call_with_retry(_call)
    return json.loads(response.choices[0].message.content)
