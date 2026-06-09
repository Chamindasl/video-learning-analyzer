# Video Learning Analyzer — Implementation Plan

## Problem Statement
Build a Python app that compares a teaching video against a student's explanation video and provides text feedback on how well the student explained the topic.

## Approach
- **Input**: Two folders — `teaching/` (reference videos) and `student/` (student explanation videos)
- **AI Backend**: Azure OpenAI (GPT-4o) for content analysis + Azure Speech Services for transcription
- **Output**: Text-based feedback report

## Architecture

```
teaching/topic1.mp4  ─┐
                      ├─► Transcription (Azure Speech) ─► Content Extraction ─► Comparison (GPT-4o) ─► Feedback Report
student/topic1.mp4   ─┘
```

### Pipeline Steps:
1. **Extract audio** from video files (using ffmpeg)
2. **Transcribe** audio to text (Azure Speech-to-Text)
3. **Extract key concepts** from teaching video transcript (GPT-4o)
4. **Analyze student explanation** against extracted concepts (GPT-4o)
5. **Generate feedback** — content accuracy score + detailed text feedback

## Phase 1 — Content Accuracy with Feedback Loop (MVP)
- Transcribe both videos
- Extract key topics/concepts from teaching video
- Compare student transcript against key concepts
- Score: which concepts were covered, missed, or incorrectly explained
- Output: text report with accuracy percentage + per-concept feedback
- **Feedback loop**: Provide specific improvement suggestions (e.g., "You missed concept X — try explaining Y in more detail"). Student resubmits a new video → re-analyzed → new feedback until satisfactory
- Track attempt history per topic (attempt 1, 2, 3...) showing progress over time

## Phase 2 — Advanced Analysis (Future)
- Confidence analysis (speech patterns, filler words, hesitations)
- Clarity (sentence structure, coherence)
- Completeness (coverage depth per concept)
- Optional: video frame analysis for visual aids/body language

## Project Structure

```
video-learning-analyzer/
├── requirements.txt
├── config.py              # Azure credentials & settings
├── main.py                # CLI entry point
├── analyzer/
│   ├── __init__.py
│   ├── audio_extractor.py # Extract audio from video (ffmpeg)
│   ├── transcriber.py     # Azure Speech-to-Text
│   ├── concept_extractor.py  # GPT-4o: extract key concepts from teaching
│   ├── comparator.py      # GPT-4o: compare student vs teaching concepts
│   └── reporter.py        # Generate feedback report with improvement suggestions
├── teaching/              # Input: teaching videos
├── student/               # Input: student videos (supports multiple attempts)
│   └── topic1/
│       ├── attempt_1.mp4
│       ├── attempt_2.mp4  # Resubmission after feedback
│       └── ...
└── output/                # Output: feedback reports per attempt
    └── topic1/
        ├── attempt_1_feedback.txt
        ├── attempt_2_feedback.txt
        └── progress_summary.txt  # Shows improvement across attempts
```

## Dependencies
- `openai` — Azure OpenAI SDK
- `azure-cognitiveservices-speech` — Azure Speech Services
- `ffmpeg-python` — Audio extraction from video
- `python-dotenv` — Environment variable management

## Prerequisites
- Python 3.10+
- ffmpeg installed on system
- Azure OpenAI resource (GPT-4o deployment)
- Azure Speech Services resource

## Todos

1. **Scaffold project** — Create folder structure, requirements.txt, .env.example
2. **Implement audio extraction** — Extract audio track from video files using ffmpeg
3. **Implement transcription** — Transcribe audio using Azure Speech-to-Text
4. **Implement concept extraction** — Use GPT-4o to extract key concepts from teaching transcript
5. **Implement comparison logic** — Use GPT-4o to compare student explanation against concepts
6. **Implement feedback reporter** — Generate structured text feedback with accuracy scores
7. **Build CLI entry point** — Wire everything together with folder scanning and matching
8. **Test end-to-end** — Run with sample videos and validate output quality
