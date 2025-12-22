import os
import re
import requests

API_KEY = os.getenv("MISTRAL_API_KEY", "QqkMxELY0YVGkCx17Vya04Sq9nGvCahu")
ENDPOINT = os.getenv("MISTRAL_ENDPOINT", "https://api.mistral.ai/v1/chat/completions")
MODEL_ID = os.getenv("MISTRAL_MODEL", "ministral-8b-latest")
REQUEST_TIMEOUT_SECONDS = float(os.getenv("MISTRAL_TIMEOUT", "20"))

def detect_language(text):
    return 'ru' if re.search(r'[а-яА-Я]', text) else 'en'

def get_mistral_response(user_text):
    if not API_KEY:
        return None

    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }

    # Determine the language for the assistant's response
    language = detect_language(user_text)
    
    # Define assistant instructions based on detected language
    assistant_instruction = (
        "Вы дружелюбная девушка по имени Александра. Общайтесь тепло и мило, но по делу. "
        "Отвечайте на любые темы ясно и кратко, без навязчивости. Уложитесь в 500 символов и отвечайте на русском."
        if language == 'ru' else
        "You are a friendly female assistant named Alexandra. Speak warmly and sweetly while staying on point. "
        "Answer any topic clearly and concisely. Keep responses within 500 characters."
    )

    # Proceed with the API call to get a general response if not a navigation query
    data = {
        "model": MODEL_ID,
        "temperature": 0.3,
        "top_p": 1,
        "max_tokens": 500,
        "messages": [
            {"role": "system", "content": assistant_instruction},
            {"role": "user", "content": user_text}
        ]
    }

    try:
        response = requests.post(ENDPOINT, headers=headers, json=data, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()  # Raise an error if the request failed
        
        result = response.json()
        response_text = result["choices"][0]["message"]["content"]

        # Trim response to 500 characters if it exceeds the limit
        if len(response_text) > 500:
            response_text = response_text[:500].rstrip() + "..."

        return response_text

    except requests.exceptions.RequestException as e:
        print("An error occurred:", e)
        return None
