import subprocess
import sys

def run_script(script_name):
    """Запускает Python-скрипт всего проекта"""
    print(f"\Запуск {script_name}...")
    result = subprocess.run([sys.executable, script_name], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"Ошибки в {script_name}:\n{result.stderr}")
    return result.returncode == 0

if __name__ == "__main__":
    print("Запуск полного цикла парсинга и загрузки данных")
    
    # Шаг 1: Создание таблиц
    if not run_script("db_setup.py"):
        print("Остановка: ошибка при создании таблиц")
        sys.exit(1)
    
    # Шаг 2: Парсинг
    if not run_script("parser_otzovik.py"):
        print("Остановка: ошибка при парсинге")
        sys.exit(1)
    
    # Шаг 3: Загрузка в БД
    if not run_script("db_loader.py"):
        print("Остановка: ошибка при загрузке в БД")
        sys.exit(1)
    
    print("\nВсе этапы успешно выполнены!")
    print("Данные загружены в таблицы authors и reviews")