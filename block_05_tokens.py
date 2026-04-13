import os
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

PRICE_INPUT_MINI  = 0.15  / 1_000_000
PRICE_OUTPUT_MINI = 0.60  / 1_000_000
PRICE_INPUT_4O    = 2.50  / 1_000_000
PRICE_OUTPUT_4O   = 10.00 / 1_000_000

YANDEX_PRICE_INPUT  = 0.20 / 1_000_000
YANDEX_PRICE_OUTPUT = 0.20 / 1_000_000


print("=== ДЕМО 1: Токены в ответе OpenAI ===")

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "Ты аналитик клиентской базы автосервиса."},
        {"role": "user",   "content": "Клиент: Иванов Андрей. Дата визита: 15.01.2024. Услуга: Замена масла. Сумма: 2500 руб."}
    ],
    temperature=0,
    max_tokens=50
)

usage = response.usage
print(f"Запрос (prompt):    {usage.prompt_tokens} токенов")
print(f"Ответ (completion): {usage.completion_tokens} токенов")
print(f"Итого:              {usage.total_tokens} токенов")


print("\n=== ДЕМО 2: Токены в ответе Яндекс ===")

API_KEY   = os.getenv('YANDEX_API_KEY')
FOLDER_ID = os.getenv('YANDEX_FOLDER_ID')

yandex_response = requests.post(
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

yandex_usage = yandex_response.json()['result']['usage']
print(f"Запрос (input):     {yandex_usage['inputTextTokens']} токенов")
print(f"Ответ (completion): {yandex_usage['completionTokens']} токенов")
print(f"Итого:              {yandex_usage['totalTokens']} токенов")


print(f"\n=== ДЕМО 3: Стоимость одного запроса ===")

cost_mini = (usage.prompt_tokens     * PRICE_INPUT_MINI +
             usage.completion_tokens * PRICE_OUTPUT_MINI)

cost_4o   = (usage.prompt_tokens     * PRICE_INPUT_4O +
             usage.completion_tokens * PRICE_OUTPUT_4O)

cost_yandex = (int(yandex_usage['inputTextTokens'])  * YANDEX_PRICE_INPUT +
               int(yandex_usage['completionTokens'])  * YANDEX_PRICE_OUTPUT)

print(f"  gpt-4o-mini:    ${cost_mini:.6f}")
print(f"  gpt-4o:         ${cost_4o:.6f}")
print(f"  YandexGPT Lite: ${cost_yandex:.6f}")


print("\n=== ДЕМО 4: Масштаб — gpt-4o-mini vs gpt-4o vs Яндекс ===")
print(f"  {'Кол-во':>8}  {'mini':>10}  {'gpt-4o':>10}  {'Яндекс':>10}")
for n in [100, 1_000, 10_000]:
    print(f"  {n:>8}  ${cost_mini*n:>9.4f}  ${cost_4o*n:>9.4f}  ${cost_yandex*n:>9.4f}")


print("\n=== ДЕМО 5: Типовые сценарии — стоимость на 1 000 записей ===")

scenarios = [
    ("Классификация (короткий prompt + 1 слово)",   50,   5),
    ("Резюме по клиенту (средний prompt + абзац)", 200, 100),
    ("Детальный анализ (длинный + развёрнутый)",   500, 300),
]

print(f"{'Сценарий':<47} {'mini':>10}  {'gpt-4o':>10}  {'Яндекс':>10}")
print("-" * 82)
for name, inp, out in scenarios:
    c_mini   = (inp * PRICE_INPUT_MINI   + out * PRICE_OUTPUT_MINI)   * 1000
    c_4o     = (inp * PRICE_INPUT_4O     + out * PRICE_OUTPUT_4O)     * 1000
    c_yandex = (inp * YANDEX_PRICE_INPUT + out * YANDEX_PRICE_OUTPUT) * 1000
    print(f"{name:<47} ${c_mini:>8.4f}  ${c_4o:>8.4f}  ${c_yandex:>8.4f}")
