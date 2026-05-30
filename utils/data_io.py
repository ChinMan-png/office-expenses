import json
import csv
import os
from datetime import datetime

from config import DATA_FILE
from models.data_manager import DataManager


def export_json(filepath: str = None) -> tuple[bool, str]:
    """Экспорт всех данных в JSON"""
    if not filepath:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"backup_export_{timestamp}.json"
    dm = DataManager()
    data = {
        "export_date": datetime.now().isoformat(),
        "version": "1.0",
        "employees": dm.get_employees(),
        "director": dm.get_director(),
        "departments": dm.get_departments(),
        "purchases": dm.get_purchases(),
        "norms": dm.get_norms()
    }
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True, f"Экспорт в {filepath} выполнен"
    except Exception as e:
        return False, f"Ошибка: {str(e)}"


def import_json(filepath: str) -> tuple[bool, str]:
    """Импорт данных из JSON с проверкой структуры"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        required_keys = ["employees", "director", "departments", "purchases", "norms"]
        missing = [key for key in required_keys if key not in data]
        if missing:
            return False, f"Структура JSON некорректна: отсутствуют разделы {', '.join(missing)}"

        dm = DataManager()
        if "employees" in data:
            dm._data["employees"] = data["employees"]
        if "director" in data:
            dm._data["director"] = data["director"]
        if "departments" in data:
            dm._data["departments"] = data["departments"]
        if "purchases" in data:
            dm._data["purchases"] = data["purchases"]
        if "norms" in data:
            dm._data["norms"] = data["norms"]
        dm.save()
        return True, f"Импорт из {filepath} выполнен успешно"
    except json.JSONDecodeError as e:
        return False, f"Ошибка парсинга JSON: {str(e)}"
    except Exception as e:
        return False, f"Ошибка: {str(e)}"


def export_purchases_csv(filepath: str = None) -> tuple[bool, str]:
    """Экспорт покупок в CSV"""
    if not filepath:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"purchases_export_{timestamp}.csv"
    dm = DataManager()
    purchases = dm.get_purchases()
    try:
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(["ID", "Дата", "Сотрудник", "Отдел", "Вид расхода", "Сумма", "Статус", "Описание", "Комментарий"])
            for p in purchases:
                writer.writerow([
                    p.get("id", ""),
                    p.get("date", ""),
                    p.get("employee", ""),
                    p.get("department", ""),
                    p.get("expense_type", ""),
                    p.get("amount", ""),
                    p.get("status", ""),
                    p.get("description", ""),
                    p.get("comment", "")
                ])
        return True, f"Экспорт покупок в {filepath} выполнен"
    except Exception as e:
        return False, f"Ошибка: {str(e)}"


def export_norms_csv(filepath: str = None) -> tuple[bool, str]:
    """Экспорт нормативов в CSV"""
    if not filepath:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"norms_export_{timestamp}.csv"
    dm = DataManager()
    norms = dm.get_norms()
    try:
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(["ID", "Отдел", "Вид расхода", "Лимит", "Перех. остаток", "Использовано", "Месяц", "Год"])
            for n in norms:
                writer.writerow([
                    n.get("id", ""),
                    n.get("department", ""),
                    n.get("expense_type", ""),
                    n.get("limit", ""),
                    n.get("previous_balance", ""),
                    n.get("used", ""),
                    n.get("month", ""),
                    n.get("year", "")
                ])
        return True, f"Экспорт нормативов в {filepath} выполнен"
    except Exception as e:
        return False, f"Ошибка: {str(e)}"


def export_report_txt(filepath: str = None) -> tuple[bool, str]:
    """Экспорт текстового отчёта в TXT"""
    if not filepath:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"report_{timestamp}.txt"
    dm = DataManager()
    employees = dm.get_employees()
    purchases = dm.get_purchases()
    norms = dm.get_norms()
    total_spent = sum(p.get("amount", 0) for p in purchases if p.get("status") == "Подтверждено")
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("ОТЧЁТ ПО ВНУТРИОФИСНЫМ РАСХОДАМ\n")
            f.write(f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n")
            f.write("1. ОБЩАЯ СТАТИСТИКА\n")
            f.write(f"   - Всего сотрудников: {len(employees)}\n")
            f.write(f"   - Всего покупок: {len(purchases)}\n")
            f.write(f"   - Подтверждённые расходы: {total_spent:,.2f} руб.\n\n")
            f.write("2. ПОКУПКИ ПО ОТДЕЛАМ\n")
            depts = {}
            for p in purchases:
                if p.get("status") == "Подтверждено":
                    dept = p.get("department") or "Администрация"
                    depts[dept] = depts.get(dept, 0) + p.get("amount", 0)
            for dept, amount in depts.items():
                f.write(f"   - {dept}: {amount:,.2f} руб.\n")
            f.write("\n3. НОРМАТИВЫ (текущий месяц)\n")
            for n in norms:
                if n.get("month") == datetime.now().month and n.get("year") == datetime.now().year:
                    f.write(f"   - {n.get('department')} / {n.get('expense_type')}: лимит {n.get('limit',0):,.2f}, использовано {n.get('used',0):,.2f}\n")
        return True, f"Отчёт сохранён в {filepath}"
    except Exception as e:
        return False, f"Ошибка: {str(e)}"

def create_backup() -> tuple[bool, str]:
    """Создаёт резервную копию текущего data.json в папке backup"""
    from models.data_manager import DataManager
    import shutil
    from datetime import datetime
    dm = DataManager()
    current_file = DATA_FILE
    if not os.path.exists(current_file):
        return False, "Файл данных не найден"
    backup_dir = os.path.join(os.path.dirname(current_file), "backup")
    os.makedirs(backup_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(backup_dir, f"manual_backup_{timestamp}.json")
    shutil.copy2(current_file, backup_path)
    return True, f"Резервная копия создана: {backup_path}"