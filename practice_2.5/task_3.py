import sqlite3
import urllib.request
import json

db_name = "currency.db"


def create_table():
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS currency_groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_name TEXT NOT NULL,
            currency_code TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()


def load_currencies():
    try:
        url = "https://www.cbr-xml-daily.ru/daily_json.js"
        response = urllib.request.urlopen(url, timeout=10)
        data = json.loads(response.read().decode('utf-8'))
        return data['Valute']
    except:
        print("Ошибка: не удалось загрузить курсы валют")
        return None


def show_all_currencies():
    currencies = load_currencies()
    if not currencies:
        return

    print("\n--- ВСЕ ВАЛЮТЫ ---")
    print("-" * 50)
    for code, info in currencies.items():
        print(f"{code} - {info['Name']}: {info['Value']:.2f} руб.")


def show_currency_by_code():
    code = input("Введите код валюты (USD, EUR и т.д.): ").upper()
    currencies = load_currencies()

    if currencies and code in currencies:
        info = currencies[code]
        print(f"\n{code} - {info['Name']}: {info['Value']:.2f} руб.")
        print(f"Номинал: {info['Nominal']}")
    else:
        print("Валюта не найдена")


def create_group():
    group_name = input("Введите название группы: ").strip()
    if not group_name:
        print("Название не может быть пустым")
        return

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT group_name FROM currency_groups WHERE group_name = ?", (group_name,))
    if cursor.fetchone():
        print("Группа уже существует")
        conn.close()
        return

    conn.close()
    print(f"Группа '{group_name}' создана!")


def show_groups():
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT group_name FROM currency_groups")
    groups = cursor.fetchall()

    if not groups:
        print("Нет созданных групп")
        conn.close()
        return

    print("\n--- ГРУППЫ ВАЛЮТ ---")
    for group in groups:
        group_name = group[0]
        cursor.execute("SELECT currency_code FROM currency_groups WHERE group_name = ?", (group_name,))
        currencies = cursor.fetchall()

        codes = [c[0] for c in currencies]
        if codes:
            print(f"{group_name}: {', '.join(codes)}")
        else:
            print(f"{group_name}: (пусто)")

    conn.close()


def add_currency_to_group():
    group_name = input("Введите название группы: ").strip()

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT group_name FROM currency_groups WHERE group_name = ?", (group_name,))
    if not cursor.fetchone():
        print("Группа не найдена")
        conn.close()
        return

    code = input("Введите код валюты (USD, EUR и т.д.): ").upper()

    currencies = load_currencies()
    if not currencies or code not in currencies:
        print("Валюта не найдена")
        conn.close()
        return

    cursor.execute("SELECT * FROM currency_groups WHERE group_name = ? AND currency_code = ?", (group_name, code))
    if cursor.fetchone():
        print("Валюта уже есть в этой группе")
        conn.close()
        return

    cursor.execute("INSERT INTO currency_groups (group_name, currency_code) VALUES (?, ?)", (group_name, code))
    conn.commit()
    conn.close()

    print(f"Валюта {code} добавлена в группу {group_name}")


def remove_currency_from_group():
    group_name = input("Введите название группы: ").strip()

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT currency_code FROM currency_groups WHERE group_name = ?", (group_name,))
    currencies = cursor.fetchall()

    if not currencies:
        print("Группа не найдена или пуста")
        conn.close()
        return

    codes = [c[0] for c in currencies]
    print(f"Валюты в группе: {', '.join(codes)}")

    code = input("Введите код валюты для удаления: ").upper()

    cursor.execute("DELETE FROM currency_groups WHERE group_name = ? AND currency_code = ?", (group_name, code))

    if cursor.rowcount > 0:
        conn.commit()
        print(f"Валюта {code} удалена из группы {group_name}")
    else:
        print("Валюта не найдена в этой группе")

    conn.close()


def show_group_currencies():
    group_name = input("Введите название группы: ").strip()

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("SELECT currency_code FROM currency_groups WHERE group_name = ?", (group_name,))
    currencies = cursor.fetchall()
    conn.close()

    if not currencies:
        print("Группа не найдена или пуста")
        return

    all_currencies = load_currencies()
    if not all_currencies:
        return

    print(f"\n--- КУРСЫ ВАЛЮТ В ГРУППЕ '{group_name}' ---")
    print("-" * 50)

    for c in currencies:
        code = c[0]
        if code in all_currencies:
            info = all_currencies[code]
            print(f"{code} - {info['Name']}: {info['Value']:.2f} руб.")
        else:
            print(f"{code} - (данные не доступны)")

create_table()

while True:
    print("\n" + "=" * 50)
    print("КУРС ВАЛЮТ (БАЗА ДАННЫХ)")
    print("=" * 50)
    print("1. Показать все валюты")
    print("2. Показать курс по коду")
    print("3. Создать группу")
    print("4. Показать все группы")
    print("5. Добавить валюту в группу")
    print("6. Удалить валюту из группы")
    print("7. Показать курсы валют из группы")
    print("8. Выход")
    print("=" * 50)

    choice = input("Выберите действие: ")

    if choice == "1":
        show_all_currencies()
    elif choice == "2":
        show_currency_by_code()
    elif choice == "3":
        create_group()
    elif choice == "4":
        show_groups()
    elif choice == "5":
        add_currency_to_group()
    elif choice == "6":
        remove_currency_from_group()
    elif choice == "7":
        show_group_currencies()
    elif choice == "8":
        print("До свидания!")
        break
    else:
        print("Неверный выбор")

    input("\nНажмите Enter для продолжения...")