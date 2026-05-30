import unittest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from controllers.users_controller import UsersController

class TestUsersController(unittest.TestCase):
    def setUp(self):
        self.controller = UsersController()

    def test_can_register_director(self):
        # Директор может зарегистрировать кого угодно
        self.assertTrue(self.controller.can_register("Директор", None, "Сотрудник", "Отдел ИТ"))
        self.assertTrue(self.controller.can_register("Директор", None, "Руководитель отдела", "Бухгалтерия"))

    def test_can_register_head_not_accountant(self):
        # Руководитель обычного отдела не может зарегистрировать бухгалтера
        self.assertFalse(self.controller.can_register("Руководитель отдела", "Отдел ИТ", "Бухгалтер", "Бухгалтерия"))
        self.assertTrue(self.controller.can_register("Руководитель отдела", "Отдел ИТ", "Сотрудник", "Отдел ИТ"))

    def test_can_delete_head_own_department(self):
        # Передаём все обязательные аргументы (логины могут быть любыми)
        self.assertTrue(self.controller.can_delete(
            "Руководитель отдела", "Отдел ИТ",
            "Сотрудник", "Отдел ИТ",
            "some_login", "current_login"
        ))

if __name__ == '__main__':
    unittest.main()