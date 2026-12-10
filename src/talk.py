import json
import sys
from pathlib import Path

# Running ``py .\talk.py`` sets the import path to src, while actions is at
# the repository root.
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import sounddevice as sd
import numpy as np
import torch
import requests
from system_prompt import SYSTEM_PROMPT
import subprocess
from faster_whisper import WhisperModel
from silero_vad import load_silero_vad
import os
from piper import PiperVoice
from piper.config import SynthesisConfig
from actions.execution_tree import execute_request

# -------------------------
# Settings
# -------------------------

SAMPLE_RATE = 16000
RECORD_SECONDS = 5
MODEL = os.getenv("MODEL")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")

# -------------------------
# Load Whisper
# -------------------------

print("Loading Whisper...")

model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8"
)

print("Whisper loaded.")

# -------------------------
# Load Piper
# -------------------------

print("Loading Piper...")

voice = PiperVoice.load(str(ROOT_DIR / "voices" / "en_US-hfc_female-medium.onnx"))

print("Piper loaded.")

syn_config = SynthesisConfig(
    length_scale=0.75
)

# -------------------------
# Load Silero VAD
# -------------------------

print("Loading Silero VAD...")

vad_model = load_silero_vad()

print("Silero VAD loaded.")

# -------------------------
# Load Application Launchers
# -------------------------

print("Loading application launchers...")

result = subprocess.run(
    [
        "powershell.exe",
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
        "Get-StartApps | Sort-Object Name | ConvertTo-Json -Compress"
    ],
    capture_output=True,
    text=True,
    encoding="utf-8",
    check=True
)

LAUNCHERS = result.stdout.strip()

SYSTEM_PROMPT = SYSTEM_PROMPT.replace(
    "__LAUNCHERS__",
    LAUNCHERS,
    1
)

print("Application launchers loaded.")


# -------------------------
# Load Ollama
# -------------------------

print("Loading Ollama...")

session = requests.Session()

response = session.post(f"http://{OLLAMA_BASE_URL}:11434/api/chat",
                    json={
                        "model": MODEL,
                        "messages": [
                        {
                         "role": "system",
                        "content": "Reply with a \".\""
                        }
                    ],
        "stream": False,
        "think": False,
        "keep_alive": -1,
    }       
)

print("Ollama loaded.")

text = ""
audio_chunks = []

# -------------------------
# Short-Term Memory
# -------------------------

conversation_history = []

CHUNK_SIZE = 512
SPEECH_THRESHOLD = 0.5
SILENCE_DURATION = 1
silence_samples = 0

speaking = False

subprocess.run("cls", shell=True)

print("Conversation Started...")

with sd.InputStream(
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    blocksize=CHUNK_SIZE
) as stream:

    while True:

        audio_chunks = []
        speaking = False

        while True:

            audio, overflowed = stream.read(CHUNK_SIZE)

            audio = np.squeeze(audio)

            audio_tensor = torch.from_numpy(audio)

            speech_probability = vad_model(
                audio_tensor,
                SAMPLE_RATE
            ).item()

            if speech_probability >= SPEECH_THRESHOLD:

                # We have speech again, so reset silence counter
                silence_samples = 0

                if not speaking:
                    speaking = True

            elif speaking:

                # We are currently in a speech session,
                # but this chunk is silence
                silence_samples += CHUNK_SIZE

                silence_seconds = silence_samples / SAMPLE_RATE

                if silence_seconds >= SILENCE_DURATION:
                    break

            if speaking:
                audio_chunks.append(audio.copy())                        

        complete_audio = np.concatenate(audio_chunks)

        segments, info = model.transcribe(
            complete_audio,
            language="en"
        )

        text = ""

        for segment in segments:
            text += segment.text

        print("You:", text.strip())

        if text.strip().lower().rstrip(".") in ["exit", "quit", "bye"]:
            break

        response = session.post(f"http://{OLLAMA_BASE_URL}:11434/api/chat",
                                json={
                                    "model": MODEL,
                                    "messages": [
                                        {
                                            "role": "system",
                                            "content": SYSTEM_PROMPT.strip()
                                        },
                                        *conversation_history,
                                        {
                                            "role": "user",
                                            "content": text.strip()
                                        }
                                    ],
                                "stream": False,
                                "format": "json",
                                "think": False,
                                "keep_alive": -1,
            }       
        )

        answer = json.loads(response.json()["message"]["content"])

        # -------------------------
        # Update Short-Term Memory
        # -------------------------

        conversation_history.append({
            "role": "user",
            "content": text.strip()
        })

        conversation_history.append({
            "role": "assistant",
            "content": json.dumps(answer)
        })

        # Retain only the last 5 question-answer pairs
        conversation_history = conversation_history[-10:]

        print(answer)

        for chunk in voice.synthesize(answer["content"], syn_config=syn_config):

            sd.play(
                chunk.audio_float_array,
                samplerate=chunk.sample_rate
            )

            sd.wait()

        if answer["action"] == "execute":
            execute_request(answer)

    exit_statement = "Have a good day! Goodbye."

    print("System:", exit_statement)

    for chunk in voice.synthesize(exit_statement, syn_config=syn_config):

        sd.play(
                chunk.audio_float_array,
                samplerate=chunk.sample_rate
        )

        sd.wait()
