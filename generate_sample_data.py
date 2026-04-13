"""
Генерирует clean_result.xlsx — тестовый датасет для Блока 6.
Структура соответствует формату из урока 13 (skiprows=3, sheet='clean_format').

Запуск: python generate_sample_data.py
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime, timedelta
import random

random.seed(42)

CLIENTS = [
    ("Иванов Андрей Сергеевич",  "+7 (905) 123-45-67", "XTA21099082345678"),
    ("Петрова Марина Игоревна",   "+7 (916) 234-56-78", "VIN987654321ABCDE"),
    ("Сидоров Дмитрий Олегович",  "+7 (926) 345-67-89", "XTA110302L2345678"),
    ("Козлова Елена Васильевна",  "+7 (903) 456-78-90", "Z94CB41AACR123456"),
    ("Новиков Павел Андреевич",   "+7 (977) 567-89-01", "VF7RDRHYE12345678"),
    ("Морозова Ольга Николаевна", "+7 (915) 678-90-12", "XTA21099082111111"),
    ("Федоров Илья Петрович",     "+7 (925) 789-01-23", "SALWA2BK9HA123456"),
    ("Волкова Анна Дмитриевна",   "+7 (906) 890-12-34", "WBA3A5C50DF123456"),
    ("Зайцев Максим Алексеевич",  "+7 (919) 901-23-45", "JN1TANZ50U0123456"),
    ("Лебедева Юлия Сергеевна",   "+7 (965) 012-34-56", "XTA21099082999999"),
]

SERVICES = [
    ("Замена масла и фильтра",       2500),
    ("Диагностика двигателя",        1800),
    ("Замена тормозных колодок",     4500),
    ("ТО-1 (15 000 км)",             6500),
    ("ТО-2 (30 000 км)",             8900),
    ("Замена свечей зажигания",      2200),
    ("Шиномонтаж + балансировка",    3200),
    ("Замена воздушного фильтра",     800),
    ("Промывка топливной системы",   3500),
    ("Замена ремня ГРМ",            12000),
]

STATUSES = ["Выполнено", "Выполнено", "Выполнено", "Выполнено", "Отменено"]
COMMENTS = [
    "Клиент доволен, рекомендован следующий визит через 10 000 км",
    "Выявлены дополнительные проблемы, клиент отказался от доп. работ",
    "Работы выполнены в срок, замечаний нет",
    "",
    "Клиент записан на повторный визит",
    "Рекомендована замена тормозных дисков на следующем ТО",
    "",
    "Использованы запчасти клиента",
    "Клиент ожидал в зоне отдыха",
    "Работы выполнены со скидкой 10% по программе лояльности",
]

def random_date(days_ago_min: int, days_ago_max: int) -> datetime:
    days_ago = random.randint(days_ago_min, days_ago_max)
    return datetime.now() - timedelta(days=days_ago)

rows = []
for client_name, phone, vin in CLIENTS:
    service_name, base_amount = random.choice(SERVICES)
    amount = base_amount + random.randint(-300, 500)
    status  = random.choice(STATUSES)
    comment = random.choice(COMMENTS)

    # Разброс дат: активные (0–90 дней), спящие (91–270), потерянные (271–600)
    category = random.choice(["active", "active", "sleeping", "lost"])
    if category == "active":
        visit_date = random_date(0, 89)
    elif category == "sleeping":
        visit_date = random_date(91, 270)
    else:
        visit_date = random_date(271, 600)

    rows.append((visit_date, client_name, phone, vin, service_name, amount, status, comment))

# ── Создаём книгу ──────────────────────────────────────────────────────────────
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "clean_format"

# Строки 1–3 — шапка (skiprows=3 в read_excel пропускает их)
ws.cell(1, 1, "Отчёт по визитам клиентов").font = Font(bold=True, size=14)
ws.cell(2, 1, f"Сформирован: {datetime.now().strftime('%d.%m.%Y')}")
ws.cell(3, 1, "Источник: CRM-система автосервиса")

# Строка 4 — заголовки столбцов
headers = ["visit_date", "client_name", "phone_norm", "vin",
           "service_name", "amount_rub", "status", "comment"]
header_fill = PatternFill("solid", fgColor="4472C4")
header_font = Font(bold=True, color="FFFFFF")
for col, h in enumerate(headers, 1):
    cell = ws.cell(4, col, h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")

# Данные — строки 5+
for row_idx, row_data in enumerate(rows, 5):
    visit_date, *rest = row_data
    ws.cell(row_idx, 1, visit_date.strftime("%d.%m.%Y"))
    for col, val in enumerate(rest, 2):
        ws.cell(row_idx, col, val)
    if row_idx % 2 == 0:
        for col in range(1, 9):
            ws.cell(row_idx, col).fill = PatternFill("solid", fgColor="EBF3FB")

# Ширина столбцов
widths = [14, 30, 20, 20, 35, 12, 15, 50]
for col, width in enumerate(widths, 1):
    ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width

wb.save("clean_result.xlsx")
print("✅ Файл clean_result.xlsx создан успешно!")
print(f"   Строк данных: {len(rows)}")
print(f"   Лист: 'clean_format', строки данных начинаются с row=5 (skiprows=3)")
