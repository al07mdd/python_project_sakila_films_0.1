# log_writer.py — запись поисковых запросов и ошибок в MongoDB
from datetime import datetime
from mongo_connector import get_mongo_connection

db = get_mongo_connection()
queries = db["final_project_queries_170225_DETKOV"]
errors = db["final_project_errors_170225_DETKOV"]

def log_search(query_type, parameters, result_count):
    """
    Запись поискового запроса в MongoDB.
    :param query_type: тип запроса (например: keyword, genre_year, actor, description)
    :param parameters: параметры поиска (словарь)
    :param result_count: количество найденных результатов
    """
    log_entry = {
        "query_type": query_type,
        "parameters": parameters,
        "result_count": result_count,
        "timestamp": datetime.now()
    }
    try:
        queries.insert_one(log_entry)
    except Exception as e:
        log_error("log_search", f"Ошибка записи лога запроса: {e} | данные: {log_entry}")


def log_error(source, message):
    """
    Запись ошибки в MongoDB.
    :param source: источник ошибки (например: имя функции)
    :param message: сообщение об ошибке
    """
    error_entry = {
        "source": source,
        "message": str(message),
        "timestamp": datetime.now()
    }
    try:
        errors.insert_one(error_entry)
    except Exception as e:
        # Если даже логирование в Mongo не удалось — выводим в консоль
        print(f"[CRITICAL LOGGING ERROR] Ошибка при записи в MongoDB: {e}")
        print(f"[SOURCE] {source} | [MESSAGE] {message}")
