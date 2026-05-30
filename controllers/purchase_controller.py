from models.data_manager import DataManager
from utils.helpers import generate_id, format_currency
from datetime import datetime


class PurchaseController:
    def __init__(self):
        self.dm = DataManager()

    def create_purchase(self, employee_name: str, expense_type: str,
                        amount: float, description: str, department: str = None,
                        comment: str = ""):
        if amount <= 0:
            return {"success": False, "message": "Сумма должна быть больше 0"}

        if department:
            check = self.dm.check_norm_limit(department, expense_type, amount)
            if not check.get("allowed", False):
                return {"success": False, "message": check.get("message", "Превышение лимита или норматив не найден")}

        purchase = {
            "id": generate_id(),
            "employee": employee_name,
            "department": department,
            "expense_type": expense_type,
            "amount": amount,
            "description": description,
            "comment": comment,
            "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "status": "На проверке",
            "receipt_path": ""
        }

        if self.dm.add_purchase(purchase):
            return {"success": True, "message": f"Покупка на {format_currency(amount)} успешно отправлена на проверку!", "purchase": purchase}
        else:
            return {"success": False, "message": "Ошибка сохранения покупки"}

    def get_purchase_by_id(self, purchase_id):
        for p in self.dm.get_purchases():
            if str(p.get("id")) == str(purchase_id):
                return p
        return None

    def get_user_purchases(self, employee_name: str):
        all_purchases = self.dm.get_purchases()
        return [p for p in all_purchases if p.get("employee") == employee_name]

    def get_all_purchases(self):
        return self.dm.get_purchases()

    def recalculate_norms(self):
        try:
            return self.dm.recalculate_all_norms()
        except Exception as e:
            print(f"Ошибка пересчёта нормативов: {e}")
            return False

    def update_purchase_status(self, purchase_id, new_status: str):
        try:
            success = self.dm.update_purchase_status(purchase_id, new_status)
            if success and new_status == "Подтверждено":
                self.recalculate_norms()
            return success
        except Exception as e:
            print(f"Ошибка обновления статуса покупки: {e}")
            return False