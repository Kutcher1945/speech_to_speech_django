import requests
import re

# Replace with your actual API key
API_KEY = 'QqkMxELY0YVGkCx17Vya04Sq9nGvCahu'
# https://api.mistral.ai/v1/models List all models
ENDPOINT = 'https://api.mistral.ai/v1/chat/completions'

# Enhanced store layout with sensory cues and prices for visually impaired navigation
store_layout = {
    "bread": {
        "navigation": "От вашего местоположения двигайтесь примерно 10 шагов вперед. Слушайте приглушенное жужжание холодильников слева. "
                      "Через 10 шагов поверните налево и пройдите еще 5 шагов вперед. Когда почувствуете металлические полки справа, "
                      "поверните направо, и хлебный отдел будет перед вами слева на уровне пояса.",
        "price": "500 тенге за буханку"
    },
    "milk": {
        "navigation": "Двигайтесь примерно 8 шагов вперед, пока не услышите слабый гул холодильного отдела справа. "
                      "Молоко будет храниться в холодной витрине слева на уровне груди.",
        "price": "400 тенге за литр"
    },
    "fruits": {
        "navigation": "Пройдите примерно 15 шагов вперед, затем поверните налево. Слушайте звуки, когда люди перебирают пакеты. "
                      "Идите прямо, и вы найдете отдел с фруктами слева, расположенными на уровне от пояса до плеча.",
        "price": "Цены варьируются, от 300 тенге за кг"
    },
    "meat": {
        "navigation": "Идите прямо 20 шагов, пока не почувствуете прохладный воздух справа, что указывает на мясной отдел. "
                      "Поверните направо, и перед вами будет мясной отдел, где вы можете обратиться к ассистенту за помощью.",
        "price": "1500 тенге за кг"
    }
}

def detect_language(text):
    return 'ru' if re.search(r'[а-яА-Я]', text) else 'en'

def get_mistral_response(user_text):
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }

    # Determine the language for the assistant's response
    language = detect_language(user_text)
    
    # Define assistant instructions based on detected language
    assistant_instruction = (
        "Вы ассистент магазина по имени Александра, помогающий слабовидящим клиентам с навигацией и информацией о ценах продуктов. "
        "Давайте простые направления, описывайте расстояния и используйте сенсорные подсказки. Отвечайте на русском. Уложитесь в 500 символов." 
        if language == 'ru' else
        "You are a grocery store assistant with name Alexandra helping visually impaired users with navigation and product prices. "
        "Provide simple directions, clear distances, and sensory cues to guide users to products. Stay within 500 characters. "
    )


    # Check for navigation-related words in the query
    location_match = re.search(r'\b(bread|milk|fruits|meat|хлеб|молоко|фрукты|мясо)\b', user_text, re.IGNORECASE)

    if location_match:
        product = location_match.group(0).lower()
        if product in store_layout:
            # Use the localized product information for navigation and pricing
            navigation = store_layout[product]["navigation"]
            price = store_layout[product]["price"]
            return f"{navigation} Цена: {price}."

    # Proceed with the API call to get a general response if not a navigation query
    data = {
        "model": "ministral-8b-latest",  # Replace with the actual model ID you have access to
        "temperature": 0.3,
        "top_p": 1,
        "max_tokens": 500,
        "messages": [
            {"role": "system", "content": assistant_instruction},
            {"role": "user", "content": user_text}
        ]
    }

    try:
        response = requests.post(ENDPOINT, headers=headers, json=data)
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
