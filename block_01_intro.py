import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))


response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {
        "role": "user",
        "content": """Клиент с 3 визитами за год — активный или пассивный? Отвечай в формате {"answer": ТВОЙ ОТВЕТ, "reason": ПРИЧИНА}"""}
    ],
    temperature=1,
    max_tokens=100
)

data = json.loads(response.choices[0].message.content)
print("Ответ:", data["answer"])
print("Причина:", data["reason"])
