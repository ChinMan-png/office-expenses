import tkinter as tk
from tkinter import ttk, messagebox
from controllers.users_controller import UsersController


class ChangePasswordWindow:
    def __init__(self, parent, login: str, full_name: str):
        self.window = tk.Toplevel(parent)
        self.window.title("Смена пароля")
        self.window.geometry("420x380")
        self.window.resizable(False, False)

        self.login = login
        self.full_name = full_name
        self.controller = UsersController()

        self.create_widgets()

    def create_widgets(self):
        ttk.Label(self.window, text="Смена пароля",
                  font=("Arial", 14, "bold")).pack(pady=15)

        ttk.Label(self.window, text=f"Пользователь: {self.full_name}",
                  foreground="blue").pack(pady=5)

        frame = ttk.LabelFrame(self.window, text=" Пароль ", padding=20)
        frame.pack(pady=10, padx=40, fill="x")

        # Текущий пароль
        ttk.Label(frame, text="Текущий пароль:").grid(row=0, column=0, sticky="w", pady=8)
        self.old_password_entry = ttk.Entry(frame, width=30, show="*")
        self.old_password_entry.grid(row=0, column=1, pady=8, padx=10)

        # Новый пароль
        ttk.Label(frame, text="Новый пароль:").grid(row=1, column=0, sticky="w", pady=8)
        self.new_password_entry = ttk.Entry(frame, width=30, show="*")
        self.new_password_entry.grid(row=1, column=1, pady=8, padx=10)

        # Подтверждение
        ttk.Label(frame, text="Подтвердите пароль:").grid(row=2, column=0, sticky="w", pady=8)
        self.confirm_password_entry = ttk.Entry(frame, width=30, show="*")
        self.confirm_password_entry.grid(row=2, column=1, pady=8, padx=10)

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(pady=25)

        ttk.Button(btn_frame, text="Сменить пароль",
                   command=self.change_password, width=20).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Отмена",
                   command=self.window.destroy, width=15).pack(side="left", padx=10)

    def change_password(self):
        old_pass = self.old_password_entry.get().strip()
        new_pass = self.new_password_entry.get().strip()
        confirm_pass = self.confirm_password_entry.get().strip()

        if not old_pass or not new_pass or not confirm_pass:
            messagebox.showwarning("Ошибка", "Все поля обязательны!")
            return

        if new_pass != confirm_pass:
            messagebox.showwarning("Ошибка", "Новый пароль и подтверждение не совпадают!")
            return

        if len(new_pass) < 3:
            messagebox.showwarning("Ошибка", "Новый пароль должен содержать минимум 3 символа!")
            return

        if self.controller.change_password(self.login, old_pass, new_pass):
            messagebox.showinfo("Успешно", "Пароль успешно изменён!")
            self.window.destroy()
        else:
            messagebox.showerror("Ошибка", "Неверный текущий пароль!")