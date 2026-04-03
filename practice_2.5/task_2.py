import sqlite3

db_name = "bardb.db"


def create_tables():
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS drinks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            alcohol_percent REAL NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cocktails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            strength REAL NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cocktail_ingredients (
            cocktail_id INTEGER,
            drink_id INTEGER,
            amount REAL,
            FOREIGN KEY (cocktail_id) REFERENCES cocktails(id),
            FOREIGN KEY (drink_id) REFERENCES drinks(id)
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM drinks")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO drinks (name, alcohol_percent, price, quantity) VALUES (?, ?, ?, ?)",
                       ("Водка", 40, 300, 10))
        cursor.execute("INSERT INTO drinks (name, alcohol_percent, price, quantity) VALUES (?, ?, ?, ?)",
                       ("Ром", 40, 350, 8))
        cursor.execute("INSERT INTO drinks (name, alcohol_percent, price, quantity) VALUES (?, ?, ?, ?)",
                       ("Текила", 38, 400, 5))
        cursor.execute("INSERT INTO drinks (name, alcohol_percent, price, quantity) VALUES (?, ?, ?, ?)",
                       ("Джин", 37.5, 320, 7))
        cursor.execute("INSERT INTO drinks (name, alcohol_percent, price, quantity) VALUES (?, ?, ?, ?)",
                       ("Сок апельсиновый", 0, 50, 20))
        cursor.execute("INSERT INTO drinks (name, alcohol_percent, price, quantity) VALUES (?, ?, ?, ?)",
                       ("Сок яблочный", 0, 50, 15))

        cursor.execute("INSERT INTO cocktails (name, price, strength) VALUES (?, ?, ?)", ("Кровавая Мэри", 350, 15))
        cursor.execute("INSERT INTO cocktails (name, price, strength) VALUES (?, ?, ?)", ("Мохито", 300, 10))
        cursor.execute("INSERT INTO cocktails (name, price, strength) VALUES (?, ?, ?)", ("Пина Колада", 380, 12))

        cursor.execute("SELECT id FROM drinks WHERE name = 'Водка'")
        vodka_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM drinks WHERE name = 'Сок томатный'")
        tomato_id = cursor.fetchone()
        if tomato_id:
            tomato_id = tomato_id[0]

        cursor.execute("SELECT id FROM cocktails WHERE name = 'Кровавая Мэри'")
        bloody_id = cursor.fetchone()[0]

        if tomato_id:
            cursor.execute("INSERT INTO cocktail_ingredients (cocktail_id, drink_id, amount) VALUES (?, ?, ?)",
                           (bloody_id, vodka_id, 50))
            cursor.execute("INSERT INTO cocktail_ingredients (cocktail_id, drink_id, amount) VALUES (?, ?, ?)",
                           (bloody_id, tomato_id, 100))

    conn.commit()
    conn.close()


def show_drinks():
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, alcohol_percent, price, quantity FROM drinks")
    drinks = cursor.fetchall()
    conn.close()

    print("\n--- НАПИТКИ НА СКЛАДЕ ---")
    if not drinks:
        print("Нет напитков")
        return

    print("-" * 70)
    for d in drinks:
        print(f"ID: {d[0]} | {d[1]} | Крепость: {d[2]}% | Цена: {d[3]} руб. | Остаток: {d[4]} шт.")
    print("-" * 70)


def show_cocktails():
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, strength FROM cocktails")
    cocktails = cursor.fetchall()
    conn.close()

    print("\n--- КОКТЕЙЛИ ---")
    if not cocktails:
        print("Нет коктейлей")
        return

    print("-" * 60)
    for c in cocktails:
        print(f"ID: {c[0]} | {c[1]} | Крепость: {c[2]}% | Цена: {c[3]} руб.")
    print("-" * 60)


def add_drink():

    print("\n--- ДОБАВЛЕНИЕ НАПИТКА ---")

    name = input("Название: ").strip()

    try:
        alcohol_percent = float(input("Крепость (%): "))
        price = float(input("Цена (руб): "))
        quantity = int(input("Количество (шт): "))
    except ValueError:
        print("Ошибка! Введите числа")
        return

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO drinks (name, alcohol_percent, price, quantity) VALUES (?, ?, ?, ?)",
                   (name, alcohol_percent, price, quantity))
    conn.commit()
    conn.close()

    print("Напиток добавлен!")


def add_cocktail():
    print("\n--- ДОБАВЛЕНИЕ КОКТЕЙЛЯ ---")

    name = input("Название коктейля: ").strip()

    try:
        price = float(input("Цена (руб): "))
    except ValueError:
        print("Ошибка! Введите число")
        return

    show_drinks()

    ingredients = []
    total_strength = 0
    total_amount = 0

    print("\nДобавьте ингредиенты (введите 0 для завершения)")
    while True:
        try:
            drink_id = int(input("ID напитка (0 - завершить): "))
            if drink_id == 0:
                break

            amount = float(input("Количество (мл): "))

            conn = sqlite3.connect(db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT alcohol_percent FROM drinks WHERE id = ?", (drink_id,))
            result = cursor.fetchone()
            conn.close()

            if result:
                ingredients.append((drink_id, amount))
                total_strength += result[0] * amount
                total_amount += amount
            else:
                print("Напиток не найден")
        except ValueError:
            print("Ошибка! Введите числа")

    if total_amount > 0:
        strength = total_strength / total_amount
    else:
        strength = 0

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO cocktails (name, price, strength) VALUES (?, ?, ?)",
                   (name, price, strength))
    cocktail_id = cursor.lastrowid

    for drink_id, amount in ingredients:
        cursor.execute("INSERT INTO cocktail_ingredients (cocktail_id, drink_id, amount) VALUES (?, ?, ?)",
                       (cocktail_id, drink_id, amount))

    conn.commit()
    conn.close()

    print(f"Коктейль '{name}' добавлен! Крепость: {strength:.1f}%")


def sell():
    print("\n--- ПРОДАЖА ---")
    print("1. Продать напиток")
    print("2. Продать коктейль")

    choice = input("Выберите: ")

    if choice == "1":
        show_drinks()
        try:
            drink_id = int(input("ID напитка: "))
            amount = int(input("Количество (шт): "))
        except ValueError:
            print("Ошибка!")
            return

        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT quantity, price FROM drinks WHERE id = ?", (drink_id,))
        result = cursor.fetchone()

        if not result:
            print("Напиток не найден")
            conn.close()
            return

        if result[0] < amount:
            print(f"Недостаточно товара! В наличии: {result[0]} шт.")
            conn.close()
            return

        new_quantity = result[0] - amount
        cursor.execute("UPDATE drinks SET quantity = ? WHERE id = ?", (new_quantity, drink_id))
        conn.commit()
        conn.close()

        total_price = result[1] * amount
        print(f"Продано! Сумма: {total_price} руб.")

    elif choice == "2":
        show_cocktails()
        try:
            cocktail_id = int(input("ID коктейля: "))
            amount = int(input("Количество (шт): "))
        except ValueError:
            print("Ошибка!")
            return

        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()

        cursor.execute("SELECT drink_id, amount FROM cocktail_ingredients WHERE cocktail_id = ?", (cocktail_id,))
        ingredients = cursor.fetchall()

        enough = True
        for drink_id, need_amount in ingredients:
            cursor.execute("SELECT quantity FROM drinks WHERE id = ?", (drink_id,))
            result = cursor.fetchone()
            if result and result[0] < need_amount * amount:
                cursor.execute("SELECT name FROM drinks WHERE id = ?", (drink_id,))
                drink_name = cursor.fetchone()[0]
                print(f"Недостаточно: {drink_name}")
                enough = False

        if not enough:
            conn.close()
            return

        for drink_id, need_amount in ingredients:
            cursor.execute("UPDATE drinks SET quantity = quantity - ? WHERE id = ?", (need_amount * amount, drink_id))

        cursor.execute("SELECT price FROM cocktails WHERE id = ?", (cocktail_id,))
        price = cursor.fetchone()[0]

        conn.commit()
        conn.close()

        total_price = price * amount
        print(f"Коктейль продан! Сумма: {total_price} руб.")
    else:
        print("Неверный выбор")


def restock():
    print("\n--- ПОПОЛНЕНИЕ ЗАПАСОВ ---")
    show_drinks()

    try:
        drink_id = int(input("ID напитка: "))
        amount = int(input("Добавляемое количество (шт): "))
    except ValueError:
        print("Ошибка!")
        return

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("UPDATE drinks SET quantity = quantity + ? WHERE id = ?", (amount, drink_id))

    if cursor.rowcount == 0:
        print("Напиток не найден")
    else:
        conn.commit()
        print(f"Добавлено {amount} шт.")

    conn.close()

create_tables()

while True:
    print("\n" + "=" * 50)
    print("🍹 I LOVE DRINK - БАРНАЯ СИСТЕМА 🍸")
    print("=" * 50)
    print("1. Показать все напитки")
    print("2. Показать все коктейли")
    print("3. Добавить напиток")
    print("4. Добавить коктейль")
    print("5. Продажа")
    print("6. Пополнение запасов")
    print("7. Выход")
    print("=" * 50)

    choice = input("Выберите действие: ")

    if choice == "1":
        show_drinks()
    elif choice == "2":
        show_cocktails()
    elif choice == "3":
        add_drink()
    elif choice == "4":
        add_cocktail()
    elif choice == "5":
        sell()
    elif choice == "6":
        restock()
    elif choice == "7":
        print("До свидания! 🍻")
        break
    else:
        print("Неверный выбор")

    input("\nНажмите Enter для продолжения...")