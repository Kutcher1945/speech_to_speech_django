import torch
import os
import wave
import numpy as np
from num2words import num2words

def silero_text_to_speech(text, filename="response_audio.wav", language="en", speaker="en_0", sample_rate=48000):
    # Load the TTS model from Silero
    model, _ = torch.hub.load(
        repo_or_dir='snakers4/silero-models',
        model='silero_tts',
        language=language,
        speaker=f'v3_{language}'
    )
    model.to('cpu')  # Use CPU for inference

    # Generate audio
    audio = model.apply_tts(text=text, speaker=speaker, sample_rate=sample_rate)

    # Save the audio to a file
    with open(filename, 'wb') as f:
        f.write(audio.numpy().tobytes())

    return filename


def preprocess_text(text):
    # Convert all numbers to words in Russian
    words = text.split()
    processed_words = []
    for word in words:
        if word.isdigit():  # Check if the word is a number
            word = num2words(int(word), lang='ru')  # Convert number to words in Russian
        processed_words.append(word)
    return " ".join(processed_words)

def text_to_speech(text, output_filename="response_audio.wav"):
    media_dir = "media"
    if not os.path.exists(media_dir):
        os.makedirs(media_dir)
    
    output_path = os.path.join(media_dir, output_filename)

    # Force language settings to Russian
    language = 'ru'
    model_id = 'v3_1_ru'  # Russian model ID
    speaker = 'xenia'   # Russian speaker, or you can use 'random' if preferred
    sample_rate = 24000

    # Convert numbers to Russian words
    text = preprocess_text(text)

    # Load TTS model for Russian
    model, _ = torch.hub.load('snakers4/silero-models', model='silero_tts', language=language, speaker=model_id)

    # Generate audio with specified speaker and text
    audio = model.apply_tts(text=text, speaker=speaker, sample_rate=sample_rate)

    # Convert audio tensor to numpy array, scale to 16-bit PCM, and save as .wav
    audio_numpy = audio.cpu().numpy()
    audio_int16 = (audio_numpy * 32767).astype(np.int16)

    with wave.open(output_path, 'wb') as f:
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