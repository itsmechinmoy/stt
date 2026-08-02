# Speech-to-Text Transcription Tool

A simple Python command-line tool that converts audio recordings into text using the [`SpeechRecognition`](https://pypi.org/project/SpeechRecognition/) library. Supports transcribing audio files or recording live from a microphone.

## Features

- Transcribe existing audio files (`.wav`, `.aiff`, `.flac` natively; other formats like `.mp3`/`.m4a` auto-converted via `pydub`)
- Live transcription from a microphone
- Choice of recognition engine: Google Web Speech API (online, free) or CMU Sphinx (offline)
- Save transcripts to a `.txt` file

## Requirements

- Python 3.8+
- [ffmpeg](https://ffmpeg.org/download.html) (only needed if transcribing non-WAV/AIFF/FLAC files)

## Installation

```bash
pip install SpeechRecognition
pip install pyaudio      # required for --mic support
pip install pydub        # required for mp3/m4a/etc. file conversion
```

> **Note:** `pip install ...` commands are run in your terminal, **not** inside a `.py` file. If you accidentally paste one into a script, Python will raise a `SyntaxError`.

### pyaudio install issues on Windows

If `pip install pyaudio` fails on Windows, install a prebuilt wheel instead:

```bash
pip install pipwin
pipwin install pyaudio
```

## Usage

Run the script with either `--file` or `--mic` (one is required).

```bash
python stt.py --file recording.wav
python stt.py --mic
```

### Options

| Flag | Short | Description |
|---|---|---|
| `--file PATH` | `-f` | Path to an audio file to transcribe |
| `--mic` | `-m` | Record and transcribe from the microphone |
| `--engine {google,sphinx}` | `-e` | Recognition engine (default: `google`) |
| `--output PATH` | `-o` | Save the transcript to a `.txt` file |
| `--duration SECONDS` | `-d` | Max seconds to record (only with `--mic`) |

### Examples

Transcribe a WAV file:
```bash
python stt.py --file recording.wav
```

Transcribe an MP3 file (requires `pydub` + `ffmpeg`):
```bash
python stt.py --file interview.mp3
```

Record from mic for up to 15 seconds and save the transcript:
```bash
python stt.py --mic --duration 15 --output transcript.txt
```

Use the offline Sphinx engine instead of Google (requires `pip install pocketsphinx`):
```bash
python stt.py --file recording.wav --engine sphinx
```

## Running from a different folder

If the script isn't in your current directory, either `cd` into its folder first:

```powershell
cd "C:\path\to\folder\containing\stt.py"
python stt.py --mic
```

or run it with the full path:

```powershell
python "C:\path\to\folder\containing\stt.py" --mic
```

## Troubleshooting

- **`[Could not understand audio]`** — the audio was unclear or silent; try speaking closer to the mic or check the file's audio quality.
- **`[Speech recognition service error: ...]`** — usually a network issue when using the `google` engine; check your internet connection or try `--engine sphinx` for offline recognition.
- **`FileNotFoundError`** — double check the path passed to `--file`.

## License

Free to use and modify for personal or educational projects.
