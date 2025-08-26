# import sounddevice as sd

# # List all available audio devices
# print(sd.query_devices())


# import requests

# API_KEY = 'QqkMxELY0YVGkCx17Vya04Sq9nGvCahu'
# url = 'https://api.mistral.ai/v1/models'

# headers = {
#     'Authorization': f'Bearer {API_KEY}',
#     'Accept': 'application/json',
# }

# response = requests.get(url, headers=headers)

# if response.status_code == 200:
#     models = response.json()
#     for model in models['data']:
#         print(f"Model ID: {model['id']}")
# else:
#     print(f"Error: {response.status_code} - {response.text}")



import sounddevice as sd

# Query and display all audio devices
def list_audio_devices():
    devices = sd.query_devices()
    print("Available audio devices:\n")

    for i, device in enumerate(devices):
        input_support = "Input" if device['max_input_channels'] > 0 else "No Input"
        output_support = "Output" if device['max_output_channels'] > 0 else "No Output"
        
        print(f"Device {i}: {device['name']}")
        print(f"   - Channels: {device['max_input_channels']} (Input), {device['max_output_channels']} (Output)")
        print(f"   - Supports: {input_support}, {output_support}\n")

# Run the function
list_audio_devices()
