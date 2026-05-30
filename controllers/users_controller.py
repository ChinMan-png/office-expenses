from models.data_manager import DataManager


class UsersController:
    def __init__(self):
        self.dm = DataManager()

    def authenticate(self, login: str, password: str):
        return self.dm.authenticate(login, password)

    def is_login_taken(self, login: str) -> bool:
        return self.dm.is_login_taken(login)

    # ---------- ВСПОМОГАТЕЛЬНЫЕ ----------
    def is_department_head_exists(self, department: str) -> bool:
        """Проверяет, есть ли уже руководитель в данном отделе"""
        for emp in self.dm.get_employees():
            if emp.get("role") == "Руководитель отдела" and emp.get("department") == department:
                return True
        return False

    # ---------- ПРАВА НА РЕГИСТРАЦИЮ ----------
    def can_register(self, current_user_role: str, current_user_department: str,
                     new_role: str, new_department: str = None) -> bool:
        # Директор
        if current_user_role == "Директор":
            if new_role == "Руководитель отдела":
                # Нельзя создать второго руководителя в том же отделе
                if self.is_department_head_exists(new_department):
                    return False
            return True

        if current_user_role == "Руководитель отдела":
            if new_department != current_user_department:
                return False
            if current_user_department == "Бухгалтерия":
                if new_role in ["Сотрудник", "Бухгалтер"]:
                    # Запрещаем создавать ещё одного руководителя
                    if new_role == "Руководитель отдела":
                        return False
                    return True
                return False
            else:
                return new_role == "Сотрудник"
        return False

    def register_user(self, user_data: dict, role: str,
                      current_user_role: str, current_user_department: str = None) -> bool:
        if not self.can_register(current_user_role, current_user_department,
                                 role, user_data.get("department")):
            return False
        return self.dm.register_user(user_data, role)

    # ---------- ПРАВА НА УДАЛЕНИЕ ----------
    def can_delete(self, current_user_role: str, current_user_department: str,
                   target_user_role: str, target_user_department: str,
                   target_user_login: str, current_user_login: str) -> bool:
        # Директор может удалить любого, кроме самого себя
        if current_user_role == "Директор":
            return True

        # Руководитель отдела
        if current_user_role == "Руководитель отдела":
            # Нельзя удалить самого себя
            if target_user_login == current_user_login:
                return False
            # Нельзя удалить другого руководителя отдела
            if target_user_role == "Руководитель отдела":
                return False
            # Нельзя удалить директора
            if target_user_role == "Директор":
                return False
            # Удалять можно только из своего отдела
            if target_user_department != current_user_department:
                return False
            # Для бухгалтерии разрешаем удалять "Сотрудник" и "Бухгалтер"
            if current_user_department == "Бухгалтерия":
                return target_user_role in ["Сотрудник", "Бухгалтер"]
            else:
                return target_user_role == "Сотрудник"

        return False

    def delete_user(self, login: str, current_user_role: str,
                    current_user_department: str, current_user_login: str) -> bool:
        all_users = self.get_all_users()
        target = next((u for u in all_users if u.get("login") == login), None)
        if not target:
            return False
        target_role = target.get("role")
        target_dept = target.get("department")

        if not self.can_delete(current_user_role, current_user_department,
                               target_role, target_dept, login, current_user_login):
            return False
        return self.dm.delete_user(login)

    # ---------- ПОЛУЧЕНИЕ ДАННЫХ ----------
    def get_employees(self):
        return self.dm.get_employees()

    def get_director(self):
        return self.dm.get_director()

    def get_departments(self):
        return self.dm.get_departments()

    def get_all_users(self):
        employees = self.get_employees()
        director = self.get_director()
        all_users = employees.copy()
        if director:
            all_users.append(director)
        return all_users

    def change_password(self, login: str, old_password: str, new_password: str) -> bool:
        return self.dm.change_password(login, old_password, new_password)

    def get_user_department(self, login: str):
        return self.dm.get_user_department(login)

    def get_user_role(self, login: str):
        return self.dm.get_user_role(login)