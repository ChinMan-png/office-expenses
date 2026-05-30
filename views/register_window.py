import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from controllers.users_controller import UsersController
from utils.data_validator import validate_employee_manual
from datetime import datetime, date


class RegisterWindow:
    def __init__(self, parent, current_user_role, current_user_department=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Регистрация нового сотрудника")
        self.window.geometry("560x700")
        self.window.resizable(False, False)
        self.current_user_role = current_user_role
        self.current_user_department = current_user_department
        self.users_controller = UsersController()
        self.create_widgets()

    def create_widgets(self):
        ttk.Label(self.window, text="Регистрация нового сотрудника",
                  font=("Arial", 14, "bold")).pack(pady=15)

        frame = ttk.LabelFrame(self.window, text=" Данные ", padding=20)
        frame.pack(pady=10, padx=40, fill="x")

        self.entries = {}
        fields = [("Логин *", "login"), ("Пароль *", "password"), ("ФИО *", "full_name")]

        row = 0
        for label_text, key in fields:
            ttk.Label(frame, text=label_text).grid(row=row, column=0, sticky="w", pady=8)
            self.entries[key] = ttk.Entry(frame, width=45)
            self.entries[key].grid(row=row, column=1, pady=8, padx=10)
            row += 1

        ttk.Label(frame, text="Дата рождения *").grid(row=row, column=0, sticky="w", pady=8)
        self.birth_date_entry = DateEntry(frame, width=42, background="darkblue",
                                          foreground="white", date_pattern="dd.mm.yyyy",
                                          maxdate=date.today())
        self.birth_date_entry.grid(row=row, column=1, pady=8, padx=10)
        row += 1

        ttk.Label(frame, text="Пол").grid(row=row, column=0, sticky="w", pady=8)
        self.gender_combo = ttk.Combobox(frame, values=["Мужской", "Женский"], state="readonly", width=42)
        self.gender_combo.grid(row=row, column=1, pady=8, padx=10)
        self.gender_combo.current(0)
        row += 1

        ttk.Label(frame, text="Роль *").grid(row=row, column=0, sticky="w", pady=8)
        self.role_combo = ttk.Combobox(frame, state="readonly", width=42)
        self.role_combo.grid(row=row, column=1, pady=8, padx=10)
        self.role_combo.bind("<<ComboboxSelected>>", self.on_role_change)
        row += 1

        ttk.Label(frame, text="Отдел").grid(row=row, column=0, sticky="w", pady=8)
        self.department_combo = ttk.Combobox(frame, state="readonly", width=42)
        self.department_combo.grid(row=row, column=1, pady=8, padx=10)

        self.load_roles()
        self.on_role_change()   # загружаем отделы для роли по умолчанию

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(pady=25)
        ttk.Button(btn_frame, text="Зарегистрировать", command=self.register_user, width=25).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Отмена", command=self.window.destroy, width=15).pack(side="left", padx=10)

    def load_roles(self):
        if self.current_user_role == "Директор":
            self.role_combo['values'] = ["Сотрудник", "Руководитель отдела", "Бухгалтер"]
        elif self.current_user_role == "Руководитель отдела":
            if self.current_user_department == "Бухгалтерия":
                self.role_combo['values'] = ["Сотрудник", "Бухгалтер"]
            else:
                self.role_combo['values'] = ["Сотрудник"]
        else:
            self.role_combo['values'] = []
        if self.role_combo['values']:
            self.role_combo.current(0)

    def load_departments(self):
        role = self.role_combo.get()
        if not role:
            return

        try:
            from models.data_manager import DataManager
            dm = DataManager()
            all_depts = dm.get_departments()
        except Exception as e:
            print("Ошибка загрузки отделов:", e)
            all_depts = []

        # Fallback, если отделов нет
        if not all_depts or len(all_depts) == 0:
            all_depts = ["Отдел ИТ", "Отдел аналитики", "Отдел рекламы", "Отдел найма", "Бухгалтерия"]
        else:
            # Очищаем от пустых строк
            all_depts = [d for d in all_depts if d and d.strip()]

        # Для бухгалтера отдел фиксирован
        if role == "Бухгалтер":
            self.department_combo.set("Бухгалтерия")
            self.department_combo.config(state="disabled")
            return
        else:
            self.department_combo.config(state="readonly")

        # Фильтрация
        if role == "Сотрудник":
            if self.current_user_role == "Руководитель отдела" and self.current_user_department == "Бухгалтерия":
                depts = all_depts
            else:
                depts = [d for d in all_depts if d != "Бухгалтерия"]
        else:
            depts = all_depts

        if not depts:
            depts = ["Отдел ИТ", "Отдел аналитики", "Отдел рекламы", "Отдел найма"]

        self.department_combo['values'] = depts
        if depts:
            self.department_combo.current(0)
        else:
            self.department_combo.set("")

    def on_role_change(self, event=None):
        self.load_departments()

    def register_user(self):
        role = self.role_combo.get()
        if not role:
            messagebox.showwarning("Ошибка", "Выберите роль!")
            return

        if role == "Бухгалтер":
            department = "Бухгалтерия"
        else:
            department = self.department_combo.get()
            if not department:
                messagebox.showwarning("Ошибка", "Выберите отдел!")
                return

        data = {
            "login": self.entries["login"].get().strip(),
            "password": self.entries["password"].get().strip(),
            "full_name": self.entries["full_name"].get().strip(),
            "birth_date": self.birth_date_entry.get(),
            "gender": self.gender_combo.get(),
            "department": department,
            "role": role,
            "registered_date": datetime.now().strftime("%d.%m.%Y")
        }

        if not data["login"] or not data["password"] or not data["full_name"]:
            messagebox.showwarning("Ошибка", "Заполните обязательные поля!")
            return

        result = validate_employee_manual(data["full_name"], data["login"], data["password"], department)
        if not result.ok:
            messagebox.showerror("Ошибка валидации", "\n".join(result.errors))
            return
        if result.warnings:
            messagebox.showwarning("Предупреждения", "\n".join(result.warnings))

        try:
            if self.users_controller.is_login_taken(data["login"]):
                messagebox.showerror("Ошибка", "Логин уже занят!")
                return

            if role == "Руководитель отдела":
                if self.users_controller.is_department_head_exists(department):
                    messagebox.showerror("Ошибка", f"В отделе '{department}' уже есть руководитель!")
                    return

            success = self.users_controller.register_user(data, role, self.current_user_role, self.current_user_department)

            if success:
                messagebox.showinfo("Успешно", f"{role} {data['full_name']} успешно зарегистрирован!")
                self.window.destroy()
            else:
                messagebox.showerror("Ошибка", "Недостаточно прав или ошибка сохранения")

        except Exception as e:
            messagebox.showerror("Ошибка", str(e))