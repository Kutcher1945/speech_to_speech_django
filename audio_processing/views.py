import os
import datetime
import uuid
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import logging

from .transcriber import transcribe_audio
from .text_to_speech import text_to_speech
from .mood_analysis import analyze_mood
from .response_generator import get_mistral_response

# Set up logging
logger = logging.getLogger(__name__)


@csrf_exempt
def upload_and_analyze_mood(request):
    """Accepts an audio file upload and runs mood analysis."""
    if request.method == 'POST' and request.FILES.get('audio'):
        media_dir = os.path.join(settings.MEDIA_ROOT, "temp_audio")
        os.makedirs(media_dir, exist_ok=True)

        uploaded_file = request.FILES['audio']
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"{timestamp}_{uuid.uuid4().hex}.wav"
        file_path = os.path.join(media_dir, file_name)

        try:
            with open(file_path, 'wb') as f:
                for chunk in uploaded_file.chunks():
                    f.write(chunk)

            result = analyze_mood(file_path)

            if result["status"] == "success":
                response_data = {
                    "status": "success",
                    "emotion": result.get("emotion", "unknown"),
                    "confidence": result.get("confidence", "N/A"),
                    "audio_path": file_path,
                }
            else:
                response_data = {
                    "status": "error",
                    "message": result.get("message", "Unknown error during mood analysis."),
                }

        except Exception as e:
            logger.exception("Error during file upload or analysis")
            return JsonResponse(
                {"status": "error", "message": f"File upload or processing error: {str(e)}"},
                status=500,
            )

        return JsonResponse(response_data)

    return JsonResponse({"status": "error", "message": "Only POST requests with audio files are allowed."}, status=405)


@csrf_exempt
def transcribe_view(request):
    """Accepts an audio file upload and returns transcription text."""
    if request.method == 'POST' and request.FILES.get('audio'):
        media_dir = os.path.join(settings.MEDIA_ROOT, "temp_audio")
        os.makedirs(media_dir, exist_ok=True)

        uploaded_file = request.FILES['audio']
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"{timestamp}_{uuid.uuid4().hex}.wav"
        file_path = os.path.join(media_dir, file_name)

        try:
            with open(file_path, 'wb') as f:
                for chunk in uploaded_file.chunks():
                    f.write(chunk)

            transcription = transcribe_audio(file_path)

            if transcription:
                return JsonResponse({"status": "success", "text": transcription})
            else:
                return JsonResponse({"status": "error", "message": "Transcription failed."}, status=500)

        except Exception as e:
            logger.exception("Error during transcription")
            return JsonResponse({"status": "error", "message": f"Error: {str(e)}"}, status=500)

    return JsonResponse({"status": "error", "message": "Only POST requests with audio files are allowed."}, status=405)


@csrf_exempt
def response_view(request):
    """Accepts text and returns Mistral AI-generated response."""
    if request.method == 'POST':
        user_text = request.POST.get("text")
        if not user_text:
            return JsonResponse({"status": "error", "message": "No text provided."}, status=400)

        try:
            response_text = get_mistral_response(user_text)
            if response_text:
                return JsonResponse({"status": "success", "response": response_text})
            else:
                return JsonResponse({"status": "error", "message": "Failed to generate response."}, status=500)
        except Exception as e:
            logger.exception("Error generating AI response")
            return JsonResponse({"status": "error", "message": f"AI error: {str(e)}"}, status=500)

    return JsonResponse({"status": "error", "message": "Only POST requests are allowed."}, status=405)


@csrf_exempt
def tts_view(request):
    """Accepts text and returns a generated speech file path."""
    if request.method == 'POST':
        response_text = request.POST.get("response")
        if not response_text:
            return JsonResponse({"status": "error", "message": "No response text provided."}, status=400)

        try:
            audio_file = text_to_speech(response_text, output_filename=f"{uuid.uuid4().hex}.wav", media_dir=settings.MEDIA_ROOT)
            return JsonResponse({"status": "success", "audio_file": audio_file})
        except Exception as e:
            logger.exception("Error during text-to-speech conversion")
            return JsonResponse({"status": "error", "message": f"TTS error: {str(e)}"}, status=500)

    return JsonResponse({"status": "error", "message": "Only POST requests are allowed."}, status=405)
