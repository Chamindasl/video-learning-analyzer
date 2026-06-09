"""Generate human-readable feedback reports."""

import os
import json
from datetime import datetime


def generate_feedback_report(comparison_result: dict, attempt_number: int = 1) -> str:
    """
    Generate a human-readable feedback report from comparison results.

    Args:
        comparison_result: Output from comparator.compare_explanation().
        attempt_number: Which attempt this is (for tracking progress).

    Returns:
        Formatted text report.
    """
    lines = []
    lines.append("=" * 60)
    lines.append(f"  FEEDBACK REPORT — Attempt #{attempt_number}")
    lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("=" * 60)
    lines.append("")

    # Overall score
    score = comparison_result.get("overall_score", 0)
    lines.append(f"[#] OVERALL SCORE: {score}/100")
    lines.append("")

    # Strengths
    strengths = comparison_result.get("strengths", [])
    if strengths:
        lines.append("[OK] STRENGTHS:")
        for s in strengths:
            lines.append(f"   • {s}")
        lines.append("")

    # Concepts covered
    covered = comparison_result.get("concepts_covered", [])
    if covered:
        lines.append("[+] CONCEPTS COVERED:")
        for c in covered:
            quality = c.get("quality", "")
            notes = c.get("notes", "")
            lines.append(f"   • {c['name']} [{quality}] — {notes}")
        lines.append("")

    # Concepts missed
    missed = comparison_result.get("concepts_missed", [])
    if missed:
        lines.append("[-] CONCEPTS MISSED:")
        for m in missed:
            importance = m.get("importance", "")
            lines.append(f"   • {m['name']} (importance: {importance})")
        lines.append("")

    # Incorrect explanations
    incorrect = comparison_result.get("concepts_incorrect", [])
    if incorrect:
        lines.append("[!]  INCORRECT EXPLANATIONS:")
        for i in incorrect:
            lines.append(f"   • {i['name']}")
            lines.append(f"     You said: {i.get('student_said', 'N/A')}")
            lines.append(f"     Correct: {i.get('correct_explanation', 'N/A')}")
        lines.append("")

    # Improvement suggestions
    suggestions = comparison_result.get("improvement_suggestions", [])
    if suggestions:
        lines.append("[*] IMPROVEMENT SUGGESTIONS:")
        for s in suggestions:
            lines.append(f"   • {s}")
        lines.append("")

    # Specific actions for next attempt
    actions = comparison_result.get("specific_actions", [])
    if actions:
        lines.append("[>] SPECIFIC ACTIONS FOR NEXT ATTEMPT:")
        for a in actions:
            lines.append(f"   → {a}")
        lines.append("")

    lines.append("=" * 60)
    return "\n".join(lines)


def save_report(report: str, output_path: str) -> None:
    """Save a feedback report to file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)


def generate_progress_summary(output_dir: str) -> str:
    """
    Generate a progress summary across all attempts for a topic.

    Args:
        output_dir: Directory containing attempt feedback files.

    Returns:
        Formatted progress summary text.
    """
    attempts = []
    for fname in sorted(os.listdir(output_dir)):
        if fname.startswith("attempt_") and fname.endswith("_feedback.json"):
            path = os.path.join(output_dir, fname)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                attempts.append(data)

    if not attempts:
        return "No attempts found."

    lines = []
    lines.append("=" * 60)
    lines.append("  PROGRESS SUMMARY")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"Total attempts: {len(attempts)}")
    lines.append("")

    for i, attempt in enumerate(attempts, 1):
        score = attempt.get("overall_score", 0)
        lines.append(f"  Attempt #{i}: {score}/100")

    if len(attempts) > 1:
        first_score = attempts[0].get("overall_score", 0)
        last_score = attempts[-1].get("overall_score", 0)
        improvement = last_score - first_score
        lines.append("")
        lines.append(f"  Improvement: {'+' if improvement >= 0 else ''}{improvement} points")

    lines.append("")
    lines.append("=" * 60)
    return "\n".join(lines)
