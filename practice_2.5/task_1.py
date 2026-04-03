import sqlite3
import os

db_name = "students.db"


def create_table():
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            patronymic TEXT NOT NULL,
            group_name TEXT NOT NULL,
            grade1 INTEGER,
            grade2 INTEGER,
            grade3 INTEGER,
            grade4 INTEGER
        )
    ''')

    conn.commit()
    conn.close()


def add_student():
    print("\n--- ДОБАВЛЕНИЕ СТУДЕНТА ---")

    first_name = input("Имя: ").strip()
    last_name = input("Фамилия: ").strip()
    patronymic = input("Отчество: ").strip()
    group_name = input("Группа: ").strip()

    grades = []
    for i in range(4):
        while True:
            try:
                grade = int(input(f"Оценка {i + 1} (от 2 до 5): "))
                if 2 <= grade <= 5:
                    grades.append(grade)
                    break
                else:
                    print("Ошибка! Оценка должна быть от 2 до 5")
            except ValueError:
                print("Ошибка! Введите число")

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO students (first_name, last_name, patronymic, group_name, grade1, grade2, grade3, grade4)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (first_name, last_name, patronymic, group_name, grades[0], grades[1], grades[2], grades[3]))

    conn.commit()
    conn.close()

    print("Студент успешно добавлен!")


def show_all_students():
    print("\n--- ВСЕ СТУДЕНТЫ ---")

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT id, first_name, last_name, patronymic, group_name FROM students")
    students = cursor.fetchall()
    conn.close()

    if not students:
        print("Список студентов пуст")
        return

    print("-" * 60)
    for s in students:
        print(f"ID: {s[0]} | {s[1]} {s[2]} {s[3]} | Группа: {s[4]}")
    print("-" * 60)


def show_one_student():
    print("\n--- ПРОСМОТР СТУДЕНТА ---")

    try:
        student_id = int(input("Введите ID студента: "))
    except ValueError:
        print("Ошибка! ID должно быть числом")
        return

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, first_name, last_name, patronymic, group_name, grade1, grade2, grade3, grade4
        FROM students WHERE id = ?
    ''', (student_id,))

    student = cursor.fetchone()
    conn.close()

    if not student:
        print("Студент не найден")
        return

    grades = [student[5], student[6], student[7], student[8]]
    average = sum(grades) / 4

    print("\n--- ИНФОРМАЦИЯ О СТУДЕНТЕ ---")
    print(f"ID: {student[0]}")
    print(f"ФИО: {student[1]} {student[2]} {student[3]}")
    print(f"Группа: {student[4]}")
    print(f"Оценки: {grades[0]}, {grades[1]}, {grades[2]}, {grades[3]}")
    print(f"Средний балл: {average:.2f}")
    print("-" * 40)


def edit_student():
    print("\n--- РЕДАКТИРОВАНИЕ СТУДЕНТА ---")

    try:
        student_id = int(input("Введите ID студента для редактирования: "))
    except ValueError:
        print("Ошибка! ID должно быть числом")
        return

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    student = cursor.fetchone()

    if not student:
        print("Студент не найден")
        conn.close()
        return

    print("Оставьте поле пустым, чтобы не менять")

    first_name = input(f"Имя ({student[1]}): ").strip()
    last_name = input(f"Фамилия ({student[2]}): ").strip()
    patronymic = input(f"Отчество ({student[3]}): ").strip()
    group_name = input(f"Группа ({student[4]}): ").strip()

    if not first_name:
        first_name = student[1]
    if not last_name:
        last_name = student[2]
    if not patronymic:
        patronymic = student[3]
    if not group_name:
        group_name = student[4]

    cursor.execute('''
        UPDATE students 
        SET first_name = ?, last_name = ?, patronymic = ?, group_name = ?
        WHERE id = ?
    ''', (first_name, last_name, patronymic, group_name, student_id))

    conn.commit()
    conn.close()

    print("Студент успешно обновлен!")


def delete_student():
    print("\n--- УДАЛЕНИЕ СТУДЕНТА ---")

    try:
        student_id = int(input("Введите ID студента для удаления: "))
    except ValueError:
        print("Ошибка! ID должно быть числом")
        return

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    if not cursor.fetchone():
        print("Студент не найден")
        conn.close()
        return

    confirm = input(f"Вы уверены, что хотите удалить студента с ID {student_id}? (да/нет): ")
    if confirm.lower() == "да":
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        print("Студент удален")
    else:
        print("Удаление отменено")

    conn.close()


def show_group_average():
    print("\n--- СРЕДНИЙ БАЛЛ ПО ГРУППЕ ---")

    group_name = input("Введите название группы: ").strip()

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT grade1, grade2, grade3, grade4 FROM students WHERE group_name = ?
    ''', (group_name,))

    students = cursor.fetchall()
    conn.close()

    if not students:
        print("Студенты в этой группе не найдены")
        return

    total_sum = 0
    total_count = 0

    for s in students:
        total_sum += s[0] + s[1] + s[2] + s[3]
        total_count += 4

    average = total_sum / total_count

    print(f"\nГруппа: {group_name}")
    print(f"Количество студентов: {len(students)}")
    print(f"Средний балл по группе: {average:.2f}")


create_table()

while True:
    print("\n" + "=" * 40)
    print("СИСТЕМА УЧЕТА СТУДЕНТОВ")
    print("=" * 40)
    print("1. Добавить студента")
    print("2. Показать всех студентов")
    print("3. Показать одного студента")
    print("4. Редактировать студента")
    print("5. Удалить студента")
    print("6. Средний балл по группе")
    print("7. Выход")
    print("=" * 40)

    choice = input("Выберите действие: ")

    if choice == "1":
        add_student()
    elif choice == "2":
        show_all_students()
    elif choice == "3":
        show_one_student()
    elif choice == "4":
        edit_student()
    elif choice == "5":
        delete_student()
    elif choice == "6":
        show_group_average()
    elif choice == "7":
        print("До свидания!")
        break
    else:
        print("Неверный выбор, попробуйте снова")

    input("\nНажмите Enter для продолжения...")