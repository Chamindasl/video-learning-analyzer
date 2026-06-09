"""Transcribe audio using Azure Speech-to-Text."""

import azure.cognitiveservices.speech as speechsdk
import config


def transcribe_audio(audio_path: str) -> str:
    """
    Transcribe an audio file to text using Azure Speech Services.

    Args:
        audio_path: Path to the WAV audio file.

    Returns:
        Full transcription text.
    """
    speech_config = speechsdk.SpeechConfig(
        subscription=config.AZURE_SPEECH_KEY,
        region=config.AZURE_SPEECH_REGION
    )
    speech_config.speech_recognition_language = "en-US"

    audio_config = speechsdk.audio.AudioConfig(filename=audio_path)
    recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    # Use continuous recognition for longer audio
    all_results = []
    done = False

    def on_recognized(evt):
        if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
            all_results.append(evt.result.text)

    def on_session_stopped(evt):
        nonlocal done
        done = True

    def on_canceled(evt):
        nonlocal done
        if evt.cancellation_details.reason == speechsdk.CancellationReason.Error:
            print(f"Speech recognition error: {evt.cancellation_details.error_details}")
        done = True

    recognizer.recognized.connect(on_recognized)
    recognizer.session_stopped.connect(on_session_stopped)
    recognizer.canceled.connect(on_canceled)

    recognizer.start_continuous_recognition()

    import time
    while not done:
        time.sleep(0.5)

    recognizer.stop_continuous_recognition()

    return " ".join(all_results)
