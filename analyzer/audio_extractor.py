"""Extract audio from video files using ffmpeg."""

import os
import subprocess
import tempfile


def extract_audio(video_path: str, output_dir: str = None) -> str:
    """
    Extract audio from a video file and save as WAV.

    Args:
        video_path: Path to the video file.
        output_dir: Directory to save the audio file. Uses temp dir if None.

    Returns:
        Path to the extracted audio WAV file.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    if output_dir is None:
        output_dir = tempfile.mkdtemp()

    base_name = os.path.splitext(os.path.basename(video_path))[0]
    audio_path = os.path.join(output_dir, f"{base_name}.wav")

    cmd = [
        "ffmpeg", "-i", video_path,
        "-vn",  # no video
        "-acodec", "pcm_s16le",  # PCM 16-bit format (required by Azure Speech)
        "-ar", "16000",  # 16kHz sample rate
        "-ac", "1",  # mono
        "-y",  # overwrite
        audio_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr}")

    return audio_path
