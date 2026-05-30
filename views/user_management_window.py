import tkinter as tk
from tkinter import ttk, messagebox
from controllers.users_controller import UsersController


class UserManagementWindow:
    def __init__(self, parent, current_user_role, current_user_department, current_user_login):
        self.window = tk.Toplevel(parent)
        self.window.title("Управление сотрудниками")
        self.window.geometry("1100x650")
        self.window.minsize(1000, 550)
        self.current_user_role = current_user_role
        self.current_user_login = current_user_login
        self.current_user_department = current_user_department
        self.users_controller = UsersController()
        self.create_widgets()
        self.load_users()

    def create_widgets(self):
        ttk.Label(self.window, text="Управление сотрудниками",
                  font=("Arial", 15, "bold")).pack(pady=12)

        table_frame = ttk.Frame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        columns = ("Логин", "ФИО", "Роль", "Отдел", "Дата рождения")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=22)

        for col in columns:
            self.tree.heading(col, text=col)

        self.tree.column("Логин", width=100)
        self.tree.column("ФИО", width=250)
        self.tree.column("Роль", width=150)
        self.tree.column("Отдел", width=180)
        self.tree.column("Дата рождения", width=130)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        bottom_frame = ttk.Frame(self.window)
        bottom_frame.pack(side="bottom", fill="x", pady=15, padx=20, anchor="w")

        style = ttk.Style()
        style.configure("Big.TButton", font=("Arial", 11, "bold"), padding=10)

        ttk.Button(bottom_frame, text="🔄 ОБНОВИТЬ СПИСОК",
                   command=self.load_users, width=25, style="Big.TButton").pack(side="left", padx=(0, 10), pady=5)

        ttk.Button(bottom_frame, text="🗑 УДАЛИТЬ СОТРУДНИКА",
                   command=self.delete_user, width=25, style="Big.TButton").pack(side="left", padx=13, pady=5)

        ttk.Button(bottom_frame, text="Закрыть окно",
                   command=self.window.destroy, width=20, style="Big.TButton").pack(side="left", padx=10, pady=5)

    def load_users(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            employees = self.users_controller.get_employees()
            director = self.users_controller.get_director()

            # Фильтрация в зависимости от роли текущего пользователя
            if self.current_user_role == "Директор":
                filtered_employees = employees
                show_director = True
            elif self.current_user_role == "Руководитель отдела":
                # Показываем только сотрудников своего отдела
                filtered_employees = [e for e in employees if e.get("department") == self.current_user_department]
                show_director = False  # директора не показываем
            else:
                filtered_employees = []
                show_director = False

            for emp in filtered_employees:
                self.tree.insert("", "end", values=(
                    emp.get("login", ""),
                    emp.get("full_name", ""),
                    emp.get("role", ""),
                    emp.get("department", "-"),
                    emp.get("registered_date", "—")
                ))

            if show_director and director:
                self.tree.insert("", "end", values=(
                    director.get("login", ""),
                    director.get("full_name", ""),
                    director.get("role", "Директор"),
                    "Администрация",
                    director.get("registered_date", "—")
                ))

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить список:\n{str(e)}")

    def delete_user(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите сотрудника для удаления!")
            return

        values = self.tree.item(selected[0])['values']
        login = values[0]
        full_name = values[1]
        target_role = values[2]
        target_dept = values[3] if len(values) > 3 else None

        if target_role == "Директор":
            messagebox.showwarning("Запрещено", "Директора удалить нельзя!")
            return

        # Дополнительная проверка прав: руководитель может удалить только сотрудника своего отдела
        if self.current_user_role == "Руководитель отдела":
            if target_dept != self.current_user_department:
                messagebox.showwarning("Запрещено", "Вы можете удалять только сотрудников своего отдела!")
                return
            # Для руководителя бухгалтерии разрешено удалять и бухгалтеров, и обычных сотрудников
            # Для обычного руководителя – только сотрудников (проверка роли уже в контроллере)
            pass

        if not messagebox.askyesno("Подтверждение", f"Уволить сотрудника?\n{full_name} ({login})"):
            return

        try:
            if self.users_controller.delete_user(login, self.current_user_role, self.current_user_department, self.current_user_login):
                messagebox.showinfo("Успешно", f"Сотрудник {full_name} удалён.")
                self.load_users()
            else:
                messagebox.showerror("Ошибка", "Недостаточно прав или ошибка удаления")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))