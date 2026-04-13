import os
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


print("=== OpenAI — ответ модели ===")

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "Ты помощник аналитика данных."},
        {"role": "user",   "content": "Скажи одним словом: клиент с 3 визитами за год активный или пассивный?"}
    ],
    temperature=0,
    max_tokens=50
)

print(response.choices[0].message.content)

print("\n--- Структура ответа ---")
print(f"ID запроса:        {response.id}")
print(f"Модель:            {response.model}")
print(f"Finish reason:     {response.choices[0].finish_reason}")
print(f"\nТокены:")
print(f"  Запрос (prompt):    {response.usage.prompt_tokens}")
print(f"  Ответ (completion): {response.usage.completion_tokens}")
print(f"  Итого:              {response.usage.total_tokens}")


print("\n\n=== Яндекс GPT — ответ модели ===")

API_KEY   = os.getenv('YANDEX_API_KEY')
FOLDER_ID = os.getenv('YANDEX_FOLDER_ID')

headers = {
    "Authorization": f"Api-Key {API_KEY}",
    "Content-Type":  "application/json"
}

body = {
    "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite",
    "completionOptions": {
        "stream":      False,
        "temperature": 0,
        "maxTokens":   50
    },
    "messages": [
        {"role": "system", "text": "Ты помощник аналитика данных."},
        {"role": "user",   "text": "Скажи одним словом: клиент с 3 визитами за год активный или пассивный?"}
    ]
}

yandex_response = requests.post(
    "https://llm.api.cloud.yandex.net/foundationModels/v1/completion",
    headers=headers,
    json=body
)

data = yandex_response.json()

print(data['result']['alternatives'][0]['message']['text'])

print("\n--- Структура ответа ---")
usage = data['result']['usage']
print(f"  Запрос (input):     {usage['inputTextTokens']}")
print(f"  Ответ (completion): {usage['completionTokens']}")
print(f"  Итого:              {usage['totalTokens']}")


print("\n\n=== Сравнение структур ответа ===")
print("OpenAI:")
print("  Текст:   response.choices[0].message.content")
print("  Токены:  response.usage.prompt_tokens / .completion_tokens")
print()
print("Яндекс:")
print("  Текст:   data['result']['alternatives'][0]['message']['text']")
print("  Токены:  data['result']['usage']['inputTextTokens'] / ['completionTokens']")
