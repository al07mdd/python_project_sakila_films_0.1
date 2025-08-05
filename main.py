# main.py — точка входа, меню и обработка команд пользователя (в стиле Windows 98)

from prompt_toolkit.shortcuts import input_dialog, yes_no_dialog, radiolist_dialog, message_dialog
import matplotlib.pyplot as plt

from mysql_connector import (
    connect_db, search_films_by_keyword, search_films_by_genre_and_years,
    get_all_genres, get_release_year_range, search_films_by_actor,
    get_film_count_by_year, search_films_by_description
)
from log_writer import log_search, log_error
from log_stats import (
    get_most_frequent_queries, get_last_unique_queries, get_last_errors
)
from formatter import (
    format_film_results_table, format_genre_results_table, format_actor_results_table,
    format_description_results_table, format_top_queries_table,
    format_latest_queries_table, format_error_log_table
)

from ui_style import win98_style


def select_option_with_mouse(title, options):
    """ отображает диалог выбора с поддержкой мыши и возвращает выбранный вариант """
    values = [(str(i), option) for i, option in enumerate(options)]
    result = radiolist_dialog(
        title=title,
        text="Выберите вариант:",
        values=values,
        style=win98_style,
        ok_text="Выбрать",
        cancel_text="Отмена"
    ).run()
    return int(result) if result is not None else None


def display_table_dialog(title, content):
    """ показывает таблицу в диалоговом окне """
    message_dialog(title=title, text=content, style=win98_style).run()


def select_genre_from_list(genres):
    """ пользовательский выбор жанра из списка. """
    if not genres:
        message_dialog(title="Жанры", text="Жанры не найдены.", style=win98_style).run()
        return None
    genres_sorted = sorted(genres)
    values = [(g, g) for g in genres_sorted]
    return radiolist_dialog(
        title="Выбор жанра",
        text="Выберите жанр из списка:",
        values=values,
        style=win98_style
    ).run()


def run_paginated_search(query_func, formatter_func, connection, params, log_type, log_params):
    """универсальная функция для выполнения поиска с постраничным выводом."""
    offset = 0
    total_found = 0

    while True:
        results = query_func(connection, *params, offset)
        if results is None:
            log_error(log_type, f"{log_type} вернул None")
            message_dialog(title="Ошибка", text="Ошибка при выполнении поиска.", style=win98_style).run()
            return
        if not results:
            if offset == 0:
                message_dialog(title="Результаты", text="Ничего не найдено.", style=win98_style).run()
            break

        content = formatter_func(results)
        display_table_dialog("Результаты поиска", content)
        total_found += len(results)

        if not yes_no_dialog(title="Продолжить", text="Показать следующие 10?", style=win98_style).run():
            break

        offset += 10

    log_search(log_type, log_params, total_found)


def main_menu():
    """ главное меню приложения """
    connection = connect_db()
    if not connection:
        message_dialog(title="Ошибка", text="Ошибка подключения к базе данных.", style=win98_style).run()
        log_error("main_menu", "Ошибка подключения к базе данных.")
        return

    while True:
        choice = select_option_with_mouse("ГЛАВНОЕ МЕНЮ", ["Выход", "Поиск фильмов", "Статистика запросов"])
        if choice == 0 or choice is None:
            message_dialog(title="Выход", text="До свидания!", style=win98_style).run()
            connection.close()
            break
        elif choice == 1:
            menu_films(connection)
        elif choice == 2:
            menu_stats()


def menu_films(connection):
    """ меню поиска фильмов по различным параметрам """
    while True:
        choice = select_option_with_mouse("ПОИСК ФИЛЬМОВ", [
            "Назад", "По ключевому слову", "По жанру и годам",
            "По имени актёра", "По описанию", "График по годам"])
        if choice == 0 or choice is None:
            break
        elif choice == 1:
            keyword_search(connection)
        elif choice == 2:
            genre_year_search(connection)
        elif choice == 3:
            actor_search(connection)
        elif choice == 4:
            description_search(connection)
        elif choice == 5:
            show_film_stats_by_year(connection)


def menu_stats():
    """ меню для отображения статистики запросов и ошибок """
    while True:
        choice = select_option_with_mouse("СТАТИСТИКА ЗАПРОСОВ", [
            "Назад", "ТОП 5 популярных запросов", "Последние 5 уникальных", "Последние 5 ошибок"])
        if choice == 0 or choice is None:
            break
        elif choice == 1:
            results = get_most_frequent_queries()
            display_table_dialog("ТОП 5 популярных запросов", format_top_queries_table(results))
        elif choice == 2:
            results = get_last_unique_queries()
            display_table_dialog("Последние 5 уникальных запросов", format_latest_queries_table(results))
        elif choice == 3:
            errors = get_last_errors()
            display_table_dialog("Последние 5 ошибок", format_error_log_table(errors))


def keyword_search(connection):
    """ поиск фильмов по ключевому слову в названии """
    keyword = input_dialog(title="Поиск по ключевому слову", text="Введите ключевое слово:", style=win98_style).run()
    if not keyword:
        return
    run_paginated_search(
        search_films_by_keyword,
        lambda results: format_film_results_table([(r[1], r[2], r[3], r[4]) for r in results]),
        connection,
        [keyword.strip()],
        "keyword",
        {"keyword": keyword.strip()}
    )


def genre_year_search(connection):
    """ поиск фильмов по жанру и диапазону годов выпуска """
    genres = get_all_genres(connection)
    year_range = get_release_year_range(connection)
    if not genres or not year_range:
        message_dialog(title="Ошибка", text="Нет данных жанров или годов.", style=win98_style).run()
        return

    genre = select_genre_from_list(genres)
    if not genre:
        return

    try:
        year_start_str = input_dialog(
            title="Начальный год",
            text=f"Введите начальный год ({year_range[0]} - {year_range[1]}):",
            style=win98_style).run().strip()
        year_end_str = input_dialog(
            title="Конечный год",
            text=f"Введите конечный год ({year_range[0]} - {year_range[1]}), "
                 f"или оставьте пустым для поиска только по {year_start_str}:",
            style=win98_style).run().strip()

        year_start = int(year_start_str)
        if year_end_str == "":
            year_end = year_start   # одиночный год
        else:
            year_end = int(year_end_str)

    except:
        message_dialog(title="Ошибка", text="Некорректный ввод года.", style=win98_style).run()
        return

    if year_start > year_end:
        message_dialog(title="Ошибка", text="Начальный год не может быть больше конечного.", style=win98_style).run()
        return

    run_paginated_search(
        search_films_by_genre_and_years,
        lambda results: format_genre_results_table([(r[1], r[2], r[3]) for r in results]),
        connection,
        [genre, year_start, year_end],
        "genre_year",
        {"genre": genre, "year_start": year_start, "year_end": year_end}
    )


def actor_search(connection):
    """ поиск фильмов по имени или фамилии актёра """
    actor = input_dialog(title="Поиск по актёру", text="Введите имя или фамилию актёра:", style=win98_style).run()
    if not actor:
        return
    run_paginated_search(
        search_films_by_actor,
        lambda results: format_actor_results_table([(r[0], r[1], r[2]) for r in results]),
        connection,
        [actor.strip()],
        "actor",
        {"actor_name": actor.strip()}
    )


def description_search(connection):
    """ поиск фильмов по ключевому слову в описании """
    keyword = input_dialog(title="Поиск по описанию", text="Введите ключевое слово:", style=win98_style).run()
    if not keyword:
        return
    run_paginated_search(
        search_films_by_description,
        lambda results: format_description_results_table([(r[0], r[1], r[2]) for r in results]),
        connection,
        [keyword.strip()],
        "description",
        {"keyword": keyword.strip()}
    )


def show_film_stats_by_year(connection):
    """ график количества фильмов по годам """
    data = get_film_count_by_year(connection)
    if data is None:
        log_error("show_film_stats_by_year", "График по годам вернул None")
        message_dialog(title="Ошибка", text="Ошибка при получении данных.", style=win98_style).run()
        return
    if not data:
        message_dialog(title="Ошибка", text="Нет данных для графика.", style=win98_style).run()
        return

    years, counts = zip(*data)
    plt.figure(figsize=(10, 5))
    plt.plot(years, counts, marker='o')
    plt.title("Количество фильмов по годам")
    plt.xlabel("Год")
    plt.ylabel("Количество фильмов")
    plt.grid(True)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    try:
        main_menu()
    except Exception as e:
        log_error("main_menu", str(e))
        message_dialog(title="Ошибка", text=f"Критическая ошибка: {e}", style=win98_style).run()
