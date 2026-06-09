# Video Learning Analyzer

A Python CLI tool that analyzes student explanation videos against teaching videos and provides iterative feedback for improvement.

## How It Works

1. **Teaching videos** go in the `teaching/` folder (one video per topic)
2. **Student videos** go in the `student/<topic>/` folder (supports multiple attempts)
3. The app transcribes both, extracts key concepts, compares them, and provides detailed feedback
4. Students can resubmit after receiving feedback — the app tracks progress

## Setup

### Prerequisites
- Python 3.10+
- [ffmpeg](https://ffmpeg.org/download.html) installed and in PATH
- Azure OpenAI resource (GPT-4o deployment)
- Azure Speech Services resource

### Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Azure credentials
```

## Usage

### Folder Structure
```
teaching/
  photosynthesis.mp4       # Teaching video for "photosynthesis" topic

student/
  photosynthesis/
    attempt_1.mp4          # First explanation attempt
    attempt_2.mp4          # Resubmission after feedback
```

### Commands

```bash
# Analyze all topics
python main.py

# Analyze a specific topic
python main.py --topic photosynthesis

# Show progress across attempts
python main.py --progress photosynthesis
```

### Output
Feedback reports are saved to `output/<topic>/`:
- `attempt_N_feedback.txt` — Human-readable feedback per attempt
- `attempt_N_feedback.json` — Raw analysis data
- `concepts.json` — Extracted teaching concepts
- `progress_summary.txt` — Improvement tracking across attempts

## Feedback Includes
- **Overall accuracy score** (0–100)
- **Concepts covered** with quality rating
- **Concepts missed** with importance level
- **Incorrect explanations** with corrections
- **Specific improvement suggestions** for next attempt
- **Progress tracking** across resubmissions
