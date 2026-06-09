"""Video Learning Analyzer — CLI Entry Point.

Analyzes student explanation videos against teaching videos
and provides iterative feedback for improvement.

Usage:
    python main.py                      # Analyze all topics
    python main.py --topic topic1       # Analyze specific topic
    python main.py --progress topic1    # Show progress for a topic
"""

import os
import sys
import json
import argparse

import config
from analyzer.audio_extractor import extract_audio
from analyzer.transcriber import transcribe_audio
from analyzer.concept_extractor import extract_concepts
from analyzer.comparator import compare_explanation
from analyzer.reporter import generate_feedback_report, save_report, generate_progress_summary
from analyzer.guideline_generator import generate_guidelines, format_guidelines


def get_teaching_videos() -> dict:
    """Get all teaching videos/transcripts mapped by topic name."""
    videos = {}
    if not os.path.exists(config.TEACHING_DIR):
        return videos
    for fname in os.listdir(config.TEACHING_DIR):
        if fname.endswith((".mp4", ".mkv", ".avi", ".mov", ".webm", ".txt")):
            topic = os.path.splitext(fname)[0]
            videos[topic] = os.path.join(config.TEACHING_DIR, fname)
    return videos


def get_student_attempts(topic: str) -> list:
    """Get all student attempt videos for a topic, sorted by attempt number."""
    topic_dir = os.path.join(config.STUDENT_DIR, topic)
    if not os.path.exists(topic_dir):
        # Check for single file in student dir (flat structure)
        for fname in os.listdir(config.STUDENT_DIR):
            if fname.startswith(topic) and fname.endswith((".mp4", ".mkv", ".avi", ".mov", ".webm")):
                return [os.path.join(config.STUDENT_DIR, fname)]
        return []

    attempts = []
    for fname in sorted(os.listdir(topic_dir)):
        if fname.endswith((".mp4", ".mkv", ".avi", ".mov", ".webm")):
            attempts.append(os.path.join(topic_dir, fname))
    return attempts


def get_previous_feedback(topic: str, attempt_number: int) -> str:
    """Get feedback from the previous attempt, if it exists."""
    if attempt_number <= 1:
        return None
    prev_feedback_path = os.path.join(
        config.OUTPUT_DIR, topic, f"attempt_{attempt_number - 1}_feedback.txt"
    )
    if os.path.exists(prev_feedback_path):
        with open(prev_feedback_path, "r", encoding="utf-8") as f:
            return f.read()
    return None


def analyze_topic(topic: str, teaching_video: str):
    """Run full analysis pipeline for a topic."""
    print(f"\n{'='*60}")
    print(f"  Analyzing topic: {topic}")
    print(f"{'='*60}")

    # Step 1 & 2: Get teaching transcript (from text file or video)
    if teaching_video.endswith(".txt"):
        print("\n[1/5] Loading teaching transcript from text file...")
        with open(teaching_video, "r", encoding="utf-8") as f:
            teaching_transcript = f.read()
        print(f"       Loaded {len(teaching_transcript.split())} words")
    else:
        print("\n[1/5] Extracting audio from teaching video...")
        teaching_audio = extract_audio(teaching_video)
        print("[2/5] Transcribing teaching video...")
        teaching_transcript = transcribe_audio(teaching_audio)
        print(f"       Transcribed {len(teaching_transcript.split())} words")

    # Step 3: Extract concepts
    print("[3/5] Extracting key concepts from teaching material...")
    concepts = extract_concepts(teaching_transcript)
    num_concepts = len(concepts.get("key_concepts", []))
    print(f"       Found {num_concepts} key concepts")

    # Save concepts for reference
    concepts_path = os.path.join(config.OUTPUT_DIR, topic, "concepts.json")
    os.makedirs(os.path.dirname(concepts_path), exist_ok=True)
    with open(concepts_path, "w", encoding="utf-8") as f:
        json.dump(concepts, f, indent=2)

    # Generate student guidelines
    print("[3.5/5] Generating student guidelines...")
    guidelines_text = generate_guidelines(concepts)
    guidelines = format_guidelines(guidelines_text, concepts)
    guidelines_path = os.path.join(config.OUTPUT_DIR, topic, "student_guidelines.txt")
    save_report(guidelines, guidelines_path)
    print(f"       Guidelines saved to: {guidelines_path}")

    # Step 4: Process student attempts
    attempts = get_student_attempts(topic)
    if not attempts:
        print(f"\n[!]  No student videos found for topic '{topic}'")
        print(f"   Place videos in: {os.path.join(config.STUDENT_DIR, topic)}/")
        return

    for i, attempt_video in enumerate(attempts, 1):
        print(f"\n[4/5] Processing student attempt #{i}: {os.path.basename(attempt_video)}")

        # Extract and transcribe student video
        student_audio = extract_audio(attempt_video)
        student_transcript = transcribe_audio(student_audio)
        print(f"       Transcribed {len(student_transcript.split())} words")

        # Get previous feedback for iterative improvement
        previous_feedback = get_previous_feedback(topic, i)

        # Compare
        print("[5/5] Analyzing explanation against teaching concepts...")
        comparison = compare_explanation(student_transcript, concepts, previous_feedback)

        # Save raw comparison data
        raw_path = os.path.join(config.OUTPUT_DIR, topic, f"attempt_{i}_feedback.json")
        os.makedirs(os.path.dirname(raw_path), exist_ok=True)
        with open(raw_path, "w", encoding="utf-8") as f:
            json.dump(comparison, f, indent=2)

        # Generate and save human-readable report
        report = generate_feedback_report(comparison, attempt_number=i)
        report_path = os.path.join(config.OUTPUT_DIR, topic, f"attempt_{i}_feedback.txt")
        save_report(report, report_path)

        print(f"\n{report}")
        print(f"\n[>] Report saved to: {report_path}")

    # Generate progress summary if multiple attempts
    if len(attempts) > 1:
        summary = generate_progress_summary(os.path.join(config.OUTPUT_DIR, topic))
        summary_path = os.path.join(config.OUTPUT_DIR, topic, "progress_summary.txt")
        save_report(summary, summary_path)
        print(f"\n{summary}")


def show_progress(topic: str):
    """Show progress summary for a topic."""
    output_dir = os.path.join(config.OUTPUT_DIR, topic)
    if not os.path.exists(output_dir):
        print(f"No results found for topic '{topic}'")
        return
    summary = generate_progress_summary(output_dir)
    print(summary)


def main():
    parser = argparse.ArgumentParser(
        description="Video Learning Analyzer — Compare student explanations against teaching videos"
    )
    parser.add_argument("--topic", help="Analyze a specific topic (by name)")
    parser.add_argument("--progress", help="Show progress summary for a topic")
    parser.add_argument("--guidelines", help="Generate and show student guidelines for a topic")
    args = parser.parse_args()

    if args.progress:
        show_progress(args.progress)
        return

    if args.guidelines:
        # Show existing guidelines or generate from teaching video
        guidelines_path = os.path.join(config.OUTPUT_DIR, args.guidelines, "student_guidelines.txt")
        if os.path.exists(guidelines_path):
            with open(guidelines_path, "r", encoding="utf-8") as f:
                print(f.read())
        else:
            print(f"No guidelines found for '{args.guidelines}'. Run analysis first to generate them.")
        return

    teaching_videos = get_teaching_videos()
    if not teaching_videos:
        print(f"[X] No teaching videos found in: {config.TEACHING_DIR}")
        print("   Place your teaching videos (mp4, mkv, avi, mov, webm) in the teaching/ folder.")
        sys.exit(1)

    if args.topic:
        if args.topic not in teaching_videos:
            print(f"[X] Topic '{args.topic}' not found. Available topics:")
            for t in teaching_videos:
                print(f"   • {t}")
            sys.exit(1)
        analyze_topic(args.topic, teaching_videos[args.topic])
    else:
        print(f"Found {len(teaching_videos)} teaching video(s)")
        for topic, video_path in teaching_videos.items():
            analyze_topic(topic, video_path)

    print("\n[OK] Analysis complete!")


if __name__ == "__main__":
    main()
