import os
import tempfile
import threading
from pydub import AudioSegment
import whisper

_MODEL_LOCK = threading.Lock()
_MODEL = whisper.load_model("base", device="cpu")


def transcribe_audio(file_path):
    try:
        print("Preparing audio...")
        audio = AudioSegment.from_file(file_path)
        audio = audio.set_frame_rate(16000).set_channels(1)

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            processed_file = tmp.name
        audio.export(processed_file, format="wav")

        print("Transcribing audio...")
        with _MODEL_LOCK:
            result = _MODEL.transcribe(processed_file)
        print("Transcription complete.")
        os.remove(processed_file)
        return result["text"]
    except Exception as e:
        print(f"Error during transcription: {e}")
        return None
