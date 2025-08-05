# ● formatter.py — функции форматирования вывода (таблицы)

from prettytable import PrettyTable

def format_film_results_table(results):
    if not results:
        return "Нет данных для отображения."
    table = PrettyTable()
    table.field_names = ["Название", "Год", "Рейтинг", "Длительность (мин.)"]
    table.align["Название"] = "l"
    table.align["Рейтинг"] = "l"
    for row in results:
        table.add_row(row)
    return table.get_string()

def format_genre_results_table(data):
    if not data:
        return "Нет данных для отображения."
    table = PrettyTable()
    table.field_names = ["Название", "Год", "Жанр"]
    table.align["Название"] = "l"
    for title, year, genre in data:
        table.add_row([title, year, genre])
    return table.get_string()

def format_actor_results_table(data):
    if not data:
        return "Нет данных для отображения."
    table = PrettyTable()
    table.field_names = ["Название", "Год", "Актёр"]
    table.align["Название"] = "l"
    table.align["Актёр"] = "l"
    for title, year, actor in data:
        table.add_row([title, year, actor])
    return table.get_string()

def format_description_results_table(data):
    if not data:
        return "Нет данных для отображения."
    table = PrettyTable()
    table.field_names = ["Название", "Год", "Описание"]
    table.align["Название"] = "l"
    table.align["Описание"] = "l"
    table.max_width["Описание"] = 100
    for title, year, description in data:
        table.add_row([title, year, description])
    return table.get_string()

def format_latest_queries_table(results):
    if not results:
        return "Нет данных."
    table = PrettyTable()
    table.field_names = ["Тип запроса", "Параметры", "Время"]
    table.align["Тип запроса"] = "l"
    table.align["Параметры"] = "l"
    for item in results:
        query_type = item["_id"]["query_type"]
        params = item["_id"]["parameters"]
        ts = item["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        table.add_row([query_type, str(params), ts])
    return table.get_string()

def format_error_log_table(errors):
    if not errors:
        return "Нет ошибок в журнале."
    table = PrettyTable()
    table.field_names = ["Время", "Источник", "Сообщение"]
    table.align["Источник"] = "l"
    table.align["Сообщение"] = "l"
    table.max_width["Сообщение"] = 60
    for err in errors:
        ts = err.get("timestamp", "N/A")
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S") if hasattr(ts, 'strftime') else str(ts)
        source = err.get("function", err.get("source", "неизвестно"))
        msg = err.get("message", "")
        table.add_row([ts_str, source, msg])
    return table.get_string()

def format_top_queries_table(results):
    if not results:
        return "Нет данных."
    table = PrettyTable()
    table.field_names = ["Тип запроса", "Параметры", "Частота"]
    table.align["Тип запроса"] = "l"
    table.align["Параметры"] = "l"
    for item in results:
        query_type = item["_id"]["query_type"]
        params = item["_id"]["parameters"]
        count = item["count"]
        table.add_row([query_type, str(params), count])
    return table.get_string()
