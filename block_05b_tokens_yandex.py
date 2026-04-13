import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY   = os.getenv('YANDEX_API_KEY')
FOLDER_ID = os.getenv('YANDEX_FOLDER_ID')

PRICE_INPUT  = 0.20 / 1_000_000
PRICE_OUTPUT = 0.20 / 1_000_000

response = requests.post(
    "https://llm.api.cloud.yandex.net/foundationModels/v1/completion",
    headers={"Authorization": f"Api-Key {API_KEY}", "Content-Type": "application/json"},
    json={
        "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite",
        "completionOptions": {"stream": False, "temperature": 0, "maxTokens": 50},
        "messages": [
            {"role": "system", "text": "Ты аналитик клиентской базы автосервиса."},
            {"role": "user",   "text": "Клиент: Иванов Андрей. Дата визита: 15.01.2024. Услуга: Замена масла. Сумма: 2500 руб."}
        ]
    }
)

data  = response.json()
usage = data['result']['usage']

inp  = int(usage['inputTextTokens'])
out  = int(usage['completionTokens'])
total = int(usage['totalTokens'])
cost  = inp * PRICE_INPUT + out * PRICE_OUTPUT

print(f"Запрос:  {inp} токенов")
print(f"Ответ:   {out} токенов")
print(f"Итого:   {total} токенов")
print(f"Стоимость: ${cost:.6f}")
print()
print(f"  100 запросов:    ${cost * 100:.4f}")
print(f"  1 000 запросов:  ${cost * 1_000:.4f}")
print(f"  10 000 запросов: ${cost * 10_000:.4f}")
