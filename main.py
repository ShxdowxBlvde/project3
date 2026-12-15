
from pprint import pprint

import psycopg2

from src.db_manager import DBManager


def display_result(title: str, data: list[dict]) -> None:
    """Выводит результаты SQL-запроса."""

    print(f"\n{'=' * 60}")
    print(title)
    print("=" * 60)

    if not data:
        print("Данные не найдены.")
        return

    for item in data:
        pprint(item)

    print(f"\nВсего записей: {len(data)}")


def display_menu() -> None:
    """Выводит главное меню."""

    print("\n" + "=" * 40)
    print("AIRPLANE TRACKER")
    print("=" * 40)
    print("1. Страны и количество самолётов")
    print("2. Все самолёты")
    print("3. Средняя скорость самолётов")
    print("4. Самолёты быстрее средней скорости")
    print("5. Поиск самолётов по позывному")
    print("0. Выход")
    print("=" * 40)


def run_application() -> None:
    """Запускает пользовательский интерфейс."""

    db_manager = None

    try:
        db_manager = DBManager()
        print("Подключение к PostgreSQL установлено.")

        while True:
            display_menu()
            choice = input("Выберите действие: ").strip()

            try:
                if choice == "1":
                    result = db_manager.get_countries_and_aeroplanes_count()
                    display_result("Количество самолётов по странам", result)

                elif choice == "2":
                    result = db_manager.get_all_aeroplanes()
                    display_result("Все самолёты", result)

                elif choice == "3":
                    avg_speed = db_manager.get_avg_speed()

                    print("\nСредняя скорость самолётов:")

                    if avg_speed is None:
                        print("Недостаточно данных для расчёта.")
                    else:
                        print(f"{avg_speed:.2f} м/с")
                        print(f"{avg_speed * 3.6:.2f} км/ч")

                elif choice == "4":
                    result = db_manager.get_aeroplanes_with_higher_speed()
                    display_result("Самолёты быстрее средней скорости", result)

                elif choice == "5":
                    keyword = input("Введите позывной или его часть: ")
                    result = db_manager.get_aeroplanes_with_keyword(keyword)
                    display_result(f"Результаты поиска: {keyword}", result)

                elif choice == "0":
                    print("Завершение работы.")
                    break

                else:
                    print("Некорректный пункт меню. Попробуйте ещё раз.")

            except (psycopg2.Error, ValueError) as error:
                print(f"\nОшибка выполнения операции: {error}")

    except psycopg2.Error as error:
        print(f"Не удалось подключиться к PostgreSQL: {error}")

    finally:
        if db_manager is not None:
            db_manager.close()


if __name__ == "__main__":
    run_application()
