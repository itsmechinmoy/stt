"""
Simple Speech-to-Text Transcription Tool
-----------------------------------------
Converts audio recordings into text using the SpeechRecognition library.

Supports:
  - Transcribing an existing audio file (WAV, AIFF, FLAC)
  - Live transcription from a microphone

Requirements:
    pip install SpeechRecognition
    # For microphone support:
    pip install pyaudio
    # For non-WAV files (mp3, m4a, etc.) you'll also need ffmpeg/pydub:
    pip install pydub

Usage:
    python main.py --file recording.wav
    python main.py --mic
    python main.py --file recording.mp3 --output transcript.txt
"""

import argparse
import os
import sys

import speech_recognition as sr


def transcribe_audio_file(file_path: str, engine: str = "google") -> str:
    """
    Transcribe an audio file to text.

    Args:
        file_path: Path to the audio file (.wav, .aiff, .flac natively;
                    other formats are auto-converted via pydub if available).
        engine: Which recognition engine to use ("google", "sphinx").

    Returns:
        The transcribed text.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    converted_path = None
    try:
        actual_path, converted_path = _ensure_compatible_format(file_path)
        recognizer = sr.Recognizer()
        with sr.AudioFile(actual_path) as source:
            audio_data = recognizer.record(source)
        return _recognize(recognizer, audio_data, engine)
    finally:
        if converted_path and os.path.exists(converted_path):
            try:
                os.remove(converted_path)
            except OSError:
                pass


def transcribe_from_microphone(duration: int = None, engine: str = "google") -> str:
    """
    Record audio from the default microphone and transcribe it.

    Args:
        duration: Max number of seconds to record. If None, records until
                   a natural pause in speech is detected.
        engine: Which recognition engine to use ("google", "sphinx").

    Returns:
        The transcribed text.
    """
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Adjusting for ambient noise... please wait.")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Listening... speak now.")
        audio_data = recognizer.listen(source, timeout=10, phrase_time_limit=duration)
        print("Processing...")

    return _recognize(recognizer, audio_data, engine)


def _recognize(recognizer: sr.Recognizer, audio_data: sr.AudioData, engine: str) -> str:
    """Dispatch to the chosen recognition engine and handle common errors."""
    try:
        if engine == "sphinx":
            # Offline recognition (requires: pip install pocketsphinx)
            return recognizer.recognize_sphinx(audio_data)
        else:
            # Google Web Speech API (free, requires internet, no API key needed
            # for limited use)
            return recognizer.recognize_google(audio_data)
    except sr.UnknownValueError:
        return "[Could not understand audio]"
    except sr.RequestError as e:
        return f"[Speech recognition service error: {e}]"


def _ensure_compatible_format(file_path: str):
    """
    SpeechRecognition's AudioFile only natively supports WAV, AIFF, and FLAC.
    If another format (e.g. mp3, m4a) is given, convert it to WAV using pydub.
    Returns (path_to_use, temp_converted_path_or_none).
    """
    ext = os.path.splitext(file_path)[1].lower()
    if ext in (".wav", ".aiff", ".aif", ".flac"):
        return file_path, None

    try:
        from pydub import AudioSegment
    except ImportError:
        raise RuntimeError(
            f"'{ext}' files require pydub + ffmpeg for conversion. "
            "Install with: pip install pydub  (and ensure ffmpeg is installed)"
        )

    print(f"Converting {ext} file to WAV for processing...")
    try:
        audio = AudioSegment.from_file(file_path)
    except FileNotFoundError as exc:
        raise RuntimeError(
            f"ffmpeg is required to convert '{ext}' files, but it was not found on PATH."
        ) from exc
    converted_path = os.path.splitext(file_path)[0] + "_converted.wav"
    audio.export(converted_path, format="wav")
    return converted_path, converted_path


def main():
    parser = argparse.ArgumentParser(description="Simple Speech-to-Text Transcription Tool")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", "-f", help="Path to an audio file to transcribe")
    group.add_argument("--mic", "-m", action="store_true", help="Record and transcribe from microphone")

    parser.add_argument(
        "--engine", "-e", choices=["google", "sphinx"], default="google",
        help="Recognition engine to use (default: google, requires internet). "
             "'sphinx' works offline but needs pocketsphinx installed."
    )
    parser.add_argument("--output", "-o", help="Optional path to save the transcript as a .txt file")
    parser.add_argument(
        "--duration", "-d", type=int, default=None,
        help="Max seconds to record from mic (only used with --mic)"
    )

    args = parser.parse_args()

    try:
        if args.mic:
            text = transcribe_from_microphone(duration=args.duration, engine=args.engine)
        else:
            text = transcribe_audio_file(args.file, engine=args.engine)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    print("\n--- Transcript ---")
    print(text)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"\nSaved transcript to {args.output}")


if __name__ == "__main__":
    main()
