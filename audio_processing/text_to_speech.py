import logging
import os
import re
import threading
import wave
import numpy as np
import torch
from num2words import num2words

logger = logging.getLogger(__name__)
_MODEL_LOCK = threading.Lock()
_MODEL_CACHE = {}


def _load_silero(language, model_id):
    cache_key = (language, model_id)
    if cache_key in _MODEL_CACHE:
        return _MODEL_CACHE[cache_key]
    model, _ = torch.hub.load(
        repo_or_dir="snakers4/silero-models",
        model="silero_tts",
        language=language,
        speaker=model_id,
    )
    model.to("cpu")
    _MODEL_CACHE[cache_key] = model
    return model


def detect_language(text: str) -> str:
    return "ru" if re.search(r"[а-яА-Я]", text) else "en"


def _sanitize_text(text: str, language: str) -> str:
    text = "".join(ch for ch in text if ch.isprintable())
    if language == "ru":
        text = re.sub(r"[^а-яА-Я0-9\s\.,!\?-]", " ", text)
    else:
        text = re.sub(r"[^a-zA-Z0-9\s\.,!\?-]", " ", text)
    return " ".join(text.split())


def preprocess_text(text: str, language: str) -> str:
    text = text.strip()
    if not text:
        raise ValueError("Empty text for TTS")

    words = text.split()
    processed_words = []
    for word in words:
        if word.isdigit():
            num_lang = "ru" if language == "ru" else "en"
            word = num2words(int(word), lang=num_lang)
        processed_words.append(word)
    cleaned = " ".join(processed_words)
    cleaned = _sanitize_text(cleaned, language)
    if not cleaned:
        raise ValueError("Text became empty after cleaning")
    return cleaned

def text_to_speech(text, output_filename="response_audio.wav", media_dir="media"):
    if not os.path.exists(media_dir):
        os.makedirs(media_dir, exist_ok=True)

    output_path = os.path.join(media_dir, output_filename)
    language = detect_language(text)
    if language == "ru":
        model_id = "v3_1_ru"
        speaker = "xenia"
    else:
        model_id = "v3_en"
        speaker = "en_0"
    sample_rate = 24000

    text = preprocess_text(text, language)
    model = _load_silero(language, model_id)

    with _MODEL_LOCK:
        logger.info("TTS: generating audio")
        audio = model.apply_tts(text=text, speaker=speaker, sample_rate=sample_rate)

    audio_numpy = audio.cpu().numpy()
    audio_int16 = (audio_numpy * 32767).astype(np.int16)

    with wave.open(output_path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(audio_int16.tobytes())

    return output_path

# def text_to_speech(text, output_filename="response_audio.wav"):
#     output_path = os.path.join("media", output_filename)
#     # Assuming your TTS function writes to output_path
#     # Add code to generate TTS output and save to output_path
#     # Example code for TTS model could be here
#     # text_to_audio_model.generate(text, output_path)
#     return output_path

# import os
# from TTS.api import TTS

# # Initialize TTS once so it doesn't re-load every time
# model_path = os.path.join("XTTS-v2", "model.pth")
# config_path = os.path.join("XTTS-v2", "config.json")
# tts = TTS(model_path=model_path, config_path=config_path)

# def text_to_speech(text, filename="response_audio.wav", language="en", speaker_id="en_0"):
#     """
#     Convert text to speech and save the output to a file.
    
#     Parameters:
#         - text: The text to be spoken.
#         - filename: The output file name.
#         - language: Language code ('en' for English, 'ru' for Russian).
#         - speaker_id: ID of the speaker.
    
#     Returns:
#         - Path to the generated audio file.
#     """
#     output_path = os.path.join("audio_processing", "static", "audio", filename)  # Ensure this path exists
#     tts.tts_to_file(text=text, speaker=speaker_id, language=language, file_path=output_path)
#     return output_path





# 🐍 Python API
# Running a multi-speaker and multi-lingual model
# import torch
# from TTS.api import TTS

# # Get device
# device = "cuda" if torch.cuda.is_available() else "cpu"

# # List available 🐸TTS models
# print(TTS().list_models())

# # Init TTS
# tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)

# # Run TTS
# # ❗ Since this model is multi-lingual voice cloning model, we must set the target speaker_wav and language
# # Text to speech list of amplitude values as output
# wav = tts.tts(text="Hello world!", speaker_wav="my/cloning/audio.wav", language="en")
# # Text to speech to a file
# tts.tts_to_file(text="Hello world!", speaker_wav="my/cloning/audio.wav", language="en", file_path="outp

# https://habr.com/ru/companies/ntechlab/articles/854724/
