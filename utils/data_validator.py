import re
from datetime import datetime


class ValidationResult:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.fixed = []

    @property
    def ok(self):
        return len(self.errors) == 0

    def add_error(self, msg):
        self.errors.append(msg)

    def add_warning(self, msg):
        self.warnings.append(msg)

    def add_fixed(self, msg):
        self.fixed.append(msg)


def validate_employee_manual(full_name: str, login: str, password: str, department: str) -> ValidationResult:
    result = ValidationResult()
    if not full_name or len(full_name.strip()) < 5:
        result.add_error("ФИО должно содержать не менее 5 символов")
    elif not re.match(r'^[а-яА-ЯёЁ\s\-]+$', full_name):
        result.add_warning("ФИО содержит недопустимые символы (разрешены только буквы, пробелы и дефис)")
    if not login or len(login) < 3:
        result.add_error("Логин должен быть не менее 3 символов")
    if not password or len(password) < 3:
        result.add_error("Пароль должен быть не менее 3 символов")
    if not department:
        result.add_warning("Отдел не выбран – рекомендуется указать")
    return result


def validate_purchase_manual(amount: float, description: str) -> ValidationResult:
    result = ValidationResult()
    if amount <= 0:
        result.add_error("Сумма должна быть больше 0")
    if not description or len(description.strip()) < 3:
        result.add_error("Описание должно содержать не менее 3 символов")
    return result


def validate_purchase_row_auto(row: dict, row_num: int, known_departments: list) -> ValidationResult:
    result = ValidationResult()
    required = ["employee", "expense_type", "amount", "description"]
    for field in required:
        if not row.get(field):
            result.add_error(f"Строка {row_num}: отсутствует обязательное поле '{field}'")
    try:
        amount = float(row.get("amount", 0))
        if amount <= 0:
            result.add_error(f"Строка {row_num}: сумма должна быть положительной")
    except:
        result.add_error(f"Строка {row_num}: сумма не является числом")
    dept = row.get("department")
    if dept and dept not in known_departments:
        result.add_warning(f"Строка {row_num}: отдел '{dept}' не найден в системе")
    return result


def validate_and_fix_purchase_row(row: dict) -> tuple[dict, ValidationResult]:
    result = ValidationResult()
    fixed_row = row.copy()
    try:
        amount = float(row.get("amount", 0))
        if amount < 0:
            fixed_row["amount"] = 0.0
            result.add_fixed(f"Отрицательная сумма '{amount}' заменена на 0")
        else:
            fixed_row["amount"] = amount
    except:
        fixed_row["amount"] = 0.0
        result.add_fixed("Некорректная сумма заменена на 0")
    # Нормализация описания (удаление лишних пробелов)
    desc = row.get("description", "").strip()
    if desc != row.get("description", ""):
        fixed_row["description"] = desc
        result.add_fixed("Описание очищено от лишних пробелов")
    if len(desc) < 3:
        result.add_warning("Описание очень короткое (менее 3 символов)")
    return fixed_row, result