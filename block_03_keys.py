from dotenv import load_dotenv
from openai import OpenAI, AuthenticationError
import os


print("=== ДЕМО 1: Загрузка ключа из .env ===")

load_dotenv()
api_key = os.getenv('OPENAI_API_KEY')

if api_key:
    print(f"✅ Ключ загружен: {api_key[:10]}...{api_key[-4:]}")
else:
    print("❌ Ключ не найден — проверьте .env файл")


print("\n=== ДЕМО 2: Ошибка 401 при неверном ключе ===")

bad_client = OpenAI(api_key="sk-НЕВЕРНЫЙ_КЛЮЧ_ДЛЯ_ДЕМОНСТРАЦИИ")

try:
    bad_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Привет"}]
    )
except AuthenticationError:
    print("❌ Ошибка: 401 Unauthorized")
    print()
    print("Что проверить:")
    print("  1. Файл .env существует в текущей папке?")
    print("  2. OPENAI_API_KEY указан без пробелов и кавычек?")
    print("  3. load_dotenv() вызван до создания клиента?")
    print("  4. Ключ не истёк и не удалён в личном кабинете?")
