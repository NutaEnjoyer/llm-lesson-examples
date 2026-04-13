import os
import time
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

PRICE_INPUT  = 0.15 / 1_000_000
PRICE_OUTPUT = 0.60 / 1_000_000


df = pd.read_excel('clean_results.xlsx', sheet_name="5_Комплексное", skiprows=3)
df.columns = ['visit_date', 'client_name', 'phone_norm', 'vin',
              'service_name', 'amount_rub', 'status', 'comment']

print(f"Загружено строк: {len(df)}")
print(df[['client_name', 'visit_date', 'service_name']].head())


SYSTEM = """Ты аналитик клиентской базы автосервиса.
По данным одного визита определи статус клиента одним словом:
- активный  (визит менее 3 месяцев назад)
- спящий    (визит 3–9 месяцев назад)
- потерянный (визит более 9 месяцев назад)
Отвечай только одним словом."""

row = df.iloc[0]
test_prompt = (f"Клиент: {row['client_name']}\n"
               f"Дата визита: {row['visit_date']}\n"
               f"Услуга: {row['service_name']}\n"
               f"Сумма: {row['amount_rub']} руб.")

print("\n=== Тест одного запроса ===")
print("Отправляем:\n", test_prompt)

test_response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": SYSTEM},
        {"role": "user",   "content": test_prompt}
    ],
    temperature=0,
    max_tokens=20
)

print("Ответ:", test_response.choices[0].message.content)
print("Токенов:", test_response.usage.total_tokens)
print("\n✅ Тест прошёл — можно запускать цикл!")


tokens_per_request = test_response.usage.total_tokens
estimated_cost = tokens_per_request * (PRICE_INPUT + PRICE_OUTPUT) * len(df)

print(f"\n=== Предварительный расчёт стоимости ===")
print(f"  Строк в датасете:       {len(df)}")
print(f"  Токенов на 1 запрос:    ~{tokens_per_request}")
print(f"  Ожидаемая стоимость:    ~${estimated_cost:.4f}")
print("\n✅ Стоимость приемлема — запускаем цикл.")


results      = []
total_tokens = 0
total_cost   = 0

for i, row in df.iterrows():
    prompt = (f"Клиент: {row['client_name']}\n"
              f"Дата визита: {row['visit_date']}\n"
              f"Услуга: {row['service_name']}\n"
              f"Сумма: {row['amount_rub']} руб.")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user",   "content": prompt}
        ],
        temperature=0,
        max_tokens=20
    )

    answer = response.choices[0].message.content.strip()
    usage  = response.usage
    cost   = usage.prompt_tokens * PRICE_INPUT + usage.completion_tokens * PRICE_OUTPUT

    results.append(answer)
    total_tokens += usage.total_tokens
    total_cost   += cost

    print(f"[{i+1}/{len(df)}] {row['client_name']}: {answer} | {usage.total_tokens} токенов")
    time.sleep(0.3)


df['ai_status'] = results
df.to_excel('result_with_ai.xlsx', index=False)

print(f"\n✅ Готово!")
print(f"   Строк обработано:  {len(df)}")
print(f"   Токенов потрачено: {total_tokens}")
print(f"   Стоимость:         ${total_cost:.4f}")
print(f"   Файл сохранён:     result_with_ai.xlsx")
