import os
from pydub import AudioSegment
import whisper

# Load the Whisper model
model = whisper.load_model("base", device="cpu")

def transcribe_audio(file_path):
    try:
        print("Preparing audio...")
        # Convert audio to the format Whisper requires
        audio = AudioSegment.from_file(file_path)
        audio = audio.set_frame_rate(16000).set_channels(1)
        processed_file = "processed_audio.wav"
        audio.export(processed_file, format="wav")

        print("Transcribing audio...")
        result = model.transcribe(processed_file)
        print("Transcription complete.")
        os.remove(processed_file)  # Clean up
        return result["text"]
    except Exception as e:
        print(f"Error during transcription: {e}")
        return None
