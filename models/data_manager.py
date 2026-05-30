# models/data_manager.py
import json
import os
from datetime import datetime
from config import DATA_FILE
from utils.constants import (
    ROLE_EMPLOYEE, ROLE_HEAD, ROLE_ACCOUNTANT, ROLE_DIRECTOR,
    STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED,
    DEFAULT_DEPARTMENTS
)


class DataManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._data = None
            cls._instance._load_data()
        return cls._instance

    def _load_data(self):
        try:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    self._data = json.load(f)
            else:
                self._data = self._create_default_data()
                self.save()
        except Exception:
            self._data = self._create_default_data()

    def save(self):
        try:
            os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
            # Резервное копирование существующего файла
            if os.path.exists(DATA_FILE):
                from datetime import datetime
                backup_dir = os.path.join(os.path.dirname(DATA_FILE), "backup")
                os.makedirs(backup_dir, exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = os.path.join(backup_dir, f"data_backup_{timestamp}.json")
                import shutil
                shutil.copy2(DATA_FILE, backup_path)
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения данных: {e}")
            return False

    def _create_default_data(self):
        return {
            "employees": [],
            "director": {},
            "departments": [{"name": d} for d in DEFAULT_DEPARTMENTS],
            "purchases": [],
            "norms": []
        }

    # ====================== АВТОРИЗАЦИЯ ======================
    def authenticate(self, login: str, password: str):
        for emp in self._data.get("employees", []):
            if emp.get("login") == login and emp.get("password") == password:
                return emp.get("role", ROLE_EMPLOYEE), emp.get("full_name", login)

        director = self._data.get("director")
        if director and director.get("login") == login and director.get("password") == password:
            return director.get("role", ROLE_DIRECTOR), director.get("full_name", login)

        return None

    # ====================== РЕГИСТРАЦИЯ ======================
    def is_login_taken(self, login: str) -> bool:
        for emp in self._data.get("employees", []):
            if emp.get("login") == login:
                return True
        director = self._data.get("director")
        if director and director.get("login") == login:
            return True
        return False

    def register_user(self, user_data: dict, role: str) -> bool:
        try:
            self._data.setdefault("employees", []).append(user_data)
            return self.save()
        except Exception:
            return False

    # ====================== УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ ======================
    def get_employees(self):
        return self._data.get("employees", [])

    def get_director(self):
        return self._data.get("director", {})

    def delete_user(self, login: str) -> bool:
        try:
            self._data["employees"] = [emp for emp in self.get_employees() if emp.get("login") != login]
            return self.save()
        except Exception:
            return False

    def change_password(self, login: str, old_password: str, new_password: str) -> bool:
        try:
            for emp in self._data.get("employees", []):
                if emp.get("login") == login and emp.get("password") == old_password:
                    emp["password"] = new_password
                    return self.save()

            director = self._data.get("director")
            if director and director.get("login") == login and director.get("password") == old_password:
                director["password"] = new_password
                return self.save()
            return False
        except Exception as e:
            print(f"Ошибка смены пароля: {e}")
            return False

    # ====================== НОРМАТИВЫ ======================
    def get_norms(self):
        return self._data.get("norms", [])

    def add_norm(self, norm: dict) -> bool:
        try:
            department = norm.get("department")
            expense_type = norm.get("expense_type")
            month = norm.get("month")
            year = norm.get("year")

            self._data["norms"] = [
                n for n in self.get_norms()
                if not (
                    n.get("department") == department and
                    n.get("expense_type") == expense_type and
                    n.get("month") == month and
                    n.get("year") == year
                )
            ]

            norm["used"] = 0.0
            norm.setdefault("previous_balance", 0.0)

            self._data.setdefault("norms", []).append(norm)
            return self.save()
        except Exception as e:
            print(f"Ошибка добавления норматива: {e}")
            return False

    def delete_norm(self, norm_id) -> bool:
        try:
            norms = self.get_norms()
            target_norm = next((n for n in norms if str(n.get("id")) == str(norm_id)), None)
            if not target_norm:
                return False

            department = target_norm.get("department")
            expense_type = target_norm.get("expense_type")
            month = target_norm.get("month")
            year = target_norm.get("year")

            self._data["norms"] = [n for n in norms if str(n.get("id")) != str(norm_id)]

            purchases = self.get_purchases()
            self._data["purchases"] = [
                p for p in purchases
                if not (
                    p.get("status") == STATUS_APPROVED and
                    p.get("department") == department and
                    p.get("expense_type") == expense_type and
                    self._is_same_month_year(p.get("date"), month, year)
                )
            ]
            return self.save()
        except Exception as e:
            print(f"Ошибка удаления норматива: {e}")
            return False

    def update_norm(self, norm_id, new_limit: float, new_previous_balance: float = 0) -> bool:
        try:
            norms = self.get_norms()
            for norm in norms:
                if str(norm.get("id")) == str(norm_id):
                    norm["limit"] = float(new_limit)
                    norm["previous_balance"] = float(new_previous_balance)
                    return self.save()
            return False
        except Exception as e:
            print(f"Ошибка обновления норматива: {e}")
            return False

    def _is_same_month_year(self, date_str: str, month: int, year: int) -> bool:
        if not date_str:
            return False
        try:
            d = datetime.strptime(date_str.split()[0], "%d.%m.%Y")
            return d.month == month and d.year == year
        except:
            return False

    def recalculate_all_norms(self):
        purchases = self.get_purchases()
        norms = self.get_norms()
        for norm in norms:
            used = 0.0
            for p in purchases:
                if (p.get("status") == STATUS_APPROVED and
                    p.get("department") == norm.get("department") and
                    p.get("expense_type") == norm.get("expense_type")):
                    try:
                        d = datetime.strptime(p.get("date", "").split()[0], "%d.%m.%Y")
                        if d.month == norm.get("month") and d.year == norm.get("year"):
                            used += float(p.get("amount", 0))
                    except:
                        continue
            norm["used"] = round(used, 2)
        return self.save()

    # ====================== ПОКУПКИ ======================
    def get_purchases(self):
        return self._data.get("purchases", [])

    def add_purchase(self, purchase):
        self._data.setdefault("purchases", []).append(purchase)
        return self.save()

    def update_purchase_status(self, purchase_id, new_status):
        for p in self.get_purchases():
            if str(p.get("id")) == str(purchase_id):
                p["status"] = new_status
                return self.save()
        return False

    def check_norm_limit(self, department, expense_type, amount):
        current_month = datetime.now().month
        current_year = datetime.now().year

        for norm in self.get_norms():
            if (norm.get("department") == department and
                norm.get("expense_type") == expense_type and
                norm.get("month") == current_month and
                norm.get("year") == current_year):

                available = norm.get("limit", 0) + norm.get("previous_balance", 0) - norm.get("used", 0)
                if amount > available:
                    return {
                        "allowed": False,
                        "available": available,
                        "message": f"Превышение лимита!\nДоступно: {available:.2f} ₽"
                    }
                return {"allowed": True, "available": available}
        return {"allowed": False, "message": "Норматив не найден"}

    def get_user_department(self, login: str):
        for emp in self.get_employees():
            if emp.get("login") == login:
                return emp.get("department")
        return None

    def get_departments(self):
        return [d["name"] for d in self._data.get("departments", [])]

    def get_available_balance(self, department: str, expense_type: str):
        current_month = datetime.now().month
        current_year = datetime.now().year

        for norm in self.get_norms():
            if (norm.get("department") == department and
                norm.get("expense_type") == expense_type and
                norm.get("month") == current_month and
                norm.get("year") == current_year):
                limit = norm.get("limit", 0)
                previous = norm.get("previous_balance", 0)
                used = norm.get("used", 0)
                available = limit + previous - used
                return {
                    "available": round(available, 2),
                    "limit": round(limit, 2),
                    "used": round(used, 2)
                }
        return None

    # ====================== ЗАКРЫТИЕ МЕСЯЦА ======================
    def get_norms_by_month_year(self, month: int, year: int):
        return [n for n in self.get_norms() if n.get("month") == month and n.get("year") == year]

    def norm_exists(self, department, expense_type, month, year):
        for n in self.get_norms():
            if (n.get("department") == department and
                n.get("expense_type") == expense_type and
                n.get("month") == month and
                n.get("year") == year):
                return True
        return False

    def close_month(self, current_month: int, current_year: int) -> bool:
        next_month = current_month + 1
        next_year = current_year
        if next_month > 12:
            next_month = 1
            next_year += 1

        current_norms = self.get_norms_by_month_year(current_month, current_year)
        if not current_norms:
            return False

        created = 0
        for norm in current_norms:
            limit = norm.get("limit", 0)
            previous = norm.get("previous_balance", 0)
            used = norm.get("used", 0)
            balance = limit + previous - used

            if not self.norm_exists(norm.get("department"), norm.get("expense_type"), next_month, next_year):
                new_norm = {
                    "id": int(datetime.now().timestamp() * 1000) + created,
                    "department": norm.get("department"),
                    "expense_type": norm.get("expense_type"),
                    "limit": limit,
                    "previous_balance": balance,
                    "used": 0.0,
                    "month": next_month,
                    "year": next_year
                }
                self._data.setdefault("norms", []).append(new_norm)
                created += 1

        if created > 0:
            return self.save()
        return True