from transformers import HubertForSequenceClassification, Wav2Vec2FeatureExtractor
import torchaudio
import torch
import torch.nn.functional as F

# Load model and feature extractor
feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained("facebook/hubert-large-ls960-ft")
model = HubertForSequenceClassification.from_pretrained("xbgoose/hubert-speech-emotion-recognition-russian-dusha-finetuned")
num2emotion = {0: 'neutral', 1: 'angry', 2: 'positive', 3: 'sad', 4: 'other'}

def analyze_mood(audio_path):
    try:
        # Load and preprocess audio
        waveform, sample_rate = torchaudio.load(audio_path, normalize=True)
        print(f"Original sample rate: {sample_rate}, waveform shape: {waveform.shape}")
        
        if sample_rate != 16000:
            transform = torchaudio.transforms.Resample(sample_rate, 16000)
            waveform = transform(waveform)
            print(f"Resampled waveform shape: {waveform.shape}")
        
        # Data augmentation for improved prediction
        augmented_waveforms = [
            waveform,
            waveform + torch.randn_like(waveform) * 0.005,  # Add slight noise
            torchaudio.transforms.PitchShift(16000, n_steps=1)(waveform)  # Slight pitch shift
        ]
        
        logits_sum = None
        for aug_waveform in augmented_waveforms:
            # Extract features
            inputs = feature_extractor(
                aug_waveform,
                sampling_rate=16000,
                return_tensors="pt",
                padding=True,
                max_length=16000 * 10,
                truncation=True
            )
            input_values = inputs['input_values'].squeeze(1)
            
            # Get mood prediction logits
            with torch.no_grad():
                logits = model(input_values).logits
                if logits_sum is None:
                    logits_sum = logits
                else:
                    logits_sum += logits

        # Average logits over augmented versions
        logits_avg = logits_sum / len(augmented_waveforms)
        
        # Calculate probabilities and determine emotion
        probabilities = F.softmax(logits_avg, dim=-1)
        confidence, predictions = torch.max(probabilities, dim=-1)
        predicted_emotion = num2emotion.get(predictions.item(), "unknown")
        
        # Apply confidence thresholding
        if confidence.item() < 0.6:  # Adjust threshold as needed
            predicted_emotion = "uncertain"
        
        print(f"Predicted emotion: {predicted_emotion}, Confidence: {confidence.item() * 100:.2f}%")
        
        return {"status": "success", "emotion": predicted_emotion, "confidence": f"{confidence.item() * 100:.2f}%"}
    except Exception as e:
        print(f"Error in analyze_mood: {e}")
        return {"status": "error", "message": str(e)}
