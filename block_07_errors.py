import os
import time
from dotenv import load_dotenv
from openai import OpenAI, AuthenticationError, RateLimitError, APIError

load_dotenv()


print("=== ДЕМО 1: Ошибка 401 Unauthorized ===")

bad_client = OpenAI(api_key="sk-НЕВЕРНЫЙ_КЛЮЧ_ДЛЯ_ДЕМОНСТРАЦИИ")
try:
    bad_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Привет"}]
    )
except AuthenticationError:
    print("❌ 401 Unauthorized")
    print("   Что проверить:")
    print("   1. Файл .env существует в текущей папке?")
    print("   2. OPENAI_API_KEY указан без пробелов и кавычек?")
    print("   3. load_dotenv() вызван до создания клиента?")
    print("   4. Ключ не истёк и не удалён в личном кабинете?")


print("\n=== ДЕМО 2: Устойчивый вызов с обработкой 429 ===")

def safe_call(client, messages, retries=3):
    for attempt in range(retries):
        try:
            return client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0,
                max_tokens=20
            )
        except RateLimitError:
            wait = 2 ** attempt
            print(f"   429 Rate Limit — ждём {wait}с (попытка {attempt+1}/{retries})")
            time.sleep(wait)
        except APIError as e:
            print(f"   API Error: {e}")
            return None
    return None

good_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
r = safe_call(good_client, [{"role": "user", "content": "Одно слово: привет"}])
if r:
    print("✅ Ответ получен:", r.choices[0].message.content.strip())


print("""
=== ИТОГ: Три правила, которые нельзя нарушать ===

  1. Ключ — только в .env, никогда в коде
     Ключ — это деньги. Утёкший ключ = чужие запросы за ваш счёт.

  2. Один запрос — один объект данных
     Не смешивайте строки в одном prompt — модель перепутает.

  3. Всегда смотреть usage
     До цикла — считать стоимость. После — проверять факт.


=== Типовые ошибки ===

  401 Unauthorized      → неверный ключ или не загружен из .env
  429 Too Many Requests → превышен лимит, нужен time.sleep()
  400 Bad Request       → неверная структура запроса (опечатка в поле)
  insufficient_quota    → кончились деньги на балансе
  finish_reason=length  → max_tokens слишком мал, ответ обрезан
  галлюцинации          → temperature слишком высокий для аналитики
  кракозябры            → проблема кодировки, использовать UTF-8


=== Место API в архитектуре решения ===

  Таблица / файл (урок 13)
          │
          ▼  нормализация данных
  Чистый датасет
          │
          ▼  цикл по строкам
  API модели (этот урок)
          │
          ▼  результат в новую колонку
  Обогащённый датасет
          │
          ▼  сохранение (урок 14)
  Google Drive / Яндекс.Диск
""")
