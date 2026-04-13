import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))


print("=== ДЕМО 1: Структура запроса ===")

messages = [
    {
        "role": "system",
        "content": "Ты аналитик данных. Отвечай кратко и по делу."
    },
    {
        "role": "user",
        "content": "Проанализируй статус клиента: 3 визита за год, последний — 8 месяцев назад, сумма 4500 руб."
    }
]

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    temperature=0,
    max_tokens=100
)

print(response.choices[0].message.content)


print("\n=== ДЕМО 2: Разница temperature ===")

prompt = "Придумай название для нового автосервиса. Одно слово."

for temp in [0, 0, 0, 1.5, 1.5, 1.5]:
    r = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=temp,
        max_tokens=20
    )
    print(f"temperature={temp}: {r.choices[0].message.content.strip()}")


print("\n=== ДЕМО 3: max_tokens=10 — ответ обрезается ===")

r = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Объясни что такое нейронная сеть за 3 предложения."}],
    temperature=0,
    max_tokens=10
)
print("Ответ:    ", r.choices[0].message.content)
print("Причина остановки:", r.choices[0].finish_reason)
