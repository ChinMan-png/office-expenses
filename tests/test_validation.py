import unittest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.data_validator import validate_employee_manual, validate_purchase_row_auto, validate_and_fix_purchase_row

class TestValidation(unittest.TestCase):
    def test_employee_manual_valid(self):
        result = validate_employee_manual("Иванов Иван", "ivanov", "12345", "Отдел ИТ")
        self.assertTrue(result.ok)
        self.assertEqual(len(result.errors), 0)

    def test_employee_manual_invalid_short_name(self):
        result = validate_employee_manual("Ив", "ivanov", "12345", "Отдел ИТ")
        self.assertFalse(result.ok)
        self.assertIn("ФИО должно содержать не менее 5 символов", result.errors)

    def test_employee_manual_invalid_login(self):
        result = validate_employee_manual("Иванов Иван", "ab", "12345", "Отдел ИТ")
        self.assertFalse(result.ok)
        self.assertIn("Логин должен быть не менее 3 символов", result.errors)

    def test_purchase_row_auto_valid(self):
        row = {"employee": "Иванов", "expense_type": "Канцелярия", "amount": "500", "description": "Бумага", "department": "Отдел ИТ"}
        result = validate_purchase_row_auto(row, 1, ["Отдел ИТ"])
        self.assertTrue(result.ok)

    def test_purchase_row_auto_missing_field(self):
        row = {"employee": "", "expense_type": "", "amount": "", "description": "", "department": ""}
        result = validate_purchase_row_auto(row, 1, ["Отдел ИТ"])
        self.assertFalse(result.ok)
        self.assertGreater(len(result.errors), 0)

    def test_purchase_row_auto_negative_amount(self):
        row = {"employee": "Иванов", "expense_type": "Канцелярия", "amount": "-100", "description": "Бумага", "department": "Отдел ИТ"}
        result = validate_purchase_row_auto(row, 1, ["Отдел ИТ"])
        self.assertFalse(result.ok)

    def test_fix_purchase_row(self):
        row = {"amount": "-50", "description": "   тест   "}
        fixed, result = validate_and_fix_purchase_row(row)
        self.assertEqual(fixed["amount"], 0.0)
        self.assertEqual(fixed["description"], "тест")
        self.assertGreater(len(result.fixed), 0)

if __name__ == '__main__':
    unittest.main()