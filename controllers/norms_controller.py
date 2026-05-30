from models.data_manager import DataManager
from datetime import datetime


class NormsController:
    def __init__(self):
        self.dm = DataManager()

    def get_norms(self):
        return self.dm.get_norms()

    def get_norms_by_department(self, department: str):
        return [n for n in self.get_norms() if n.get("department") == department]

    def add_norm(self, norm: dict) -> bool:
        return self.dm.add_norm(norm)

    def update_norm(self, norm_id, new_limit: float, new_previous_balance: float = 0) -> bool:
        try:
            if new_limit <= 0:
                return False
            if new_previous_balance < 0:
                return False
            return self.dm.update_norm(norm_id, new_limit, new_previous_balance)
        except Exception as e:
            print(f"Ошибка обновления норматива: {e}")
            return False

    def delete_norm(self, norm_id) -> bool:
        return self.dm.delete_norm(norm_id)

    def recalculate_norms(self):
        try:
            return self.dm.recalculate_all_norms()
        except Exception as e:
            print(f"Ошибка пересчёта нормативов: {e}")
            return False

    def get_available_balance(self, department: str, expense_type: str):
        return self.dm.get_available_balance(department, expense_type)

    def check_norm_limit(self, department: str, expense_type: str, amount: float):
        return self.dm.check_norm_limit(department, expense_type, amount)

    def close_month(self, current_month: int, current_year: int) -> bool:
        try:
            return self.dm.close_month(current_month, current_year)
        except Exception as e:
            print(f"Ошибка закрытия месяца: {e}")
            return False