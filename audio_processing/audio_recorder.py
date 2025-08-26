# import sounddevice as sd
# import numpy as np
# import wave

# def record_audio(duration=5, filename="temp_audio.wav", device=11):
#     fs = 44100  # Sample rate
#     print("Recording...")
#     # Set the device parameter to use the specific microphone device ID
#     audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16', device=device)
#     sd.wait()
#     print("Recording finished.")

#     # Save the recorded audio to a .wav file
#     with wave.open(filename, 'wb') as wf:
#         wf.setnchannels(1)
#         wf.setsampwidth(np.dtype('int16').itemsize)
#         wf.setframerate(fs)
#         wf.writeframes(audio.tobytes())

#     return filename
