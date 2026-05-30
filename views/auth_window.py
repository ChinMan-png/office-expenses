import tkinter as tk
from tkinter import ttk, messagebox
from controllers.users_controller import UsersController


class AuthWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Учёт внутриофисных расходов — Вход")
        self.root.geometry("500x420")
        self.root.resizable(False, False)
        self.center_window()
        self.users_controller = UsersController()
        self.create_widgets()

    def center_window(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 500) // 2
        y = (screen_height - 420) // 2
        self.root.geometry(f"500x420+{x}+{y}")

    def create_widgets(self):
        ttk.Label(self.root, text="Учёт внутриофисных расходов",
                  font=("Arial", 16, "bold")).pack(pady=20)
        ttk.Label(self.root, text="Вход в систему", font=("Arial", 12)).pack(pady=5)

        frame = ttk.LabelFrame(self.root, text=" Авторизация ", padding=20)
        frame.pack(pady=10, padx=50, fill="x")

        ttk.Label(frame, text="Логин:").grid(row=0, column=0, sticky="w", pady=8)
        self.login_entry = ttk.Entry(frame, width=35)
        self.login_entry.grid(row=0, column=1, pady=8, padx=10)

        ttk.Label(frame, text="Пароль:").grid(row=1, column=0, sticky="w", pady=8)
        self.password_entry = ttk.Entry(frame, width=35, show="*")
        self.password_entry.grid(row=1, column=1, pady=8, padx=10)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Войти", width=20, command=self.login).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Выход", width=15, command=self.root.quit).pack(side="left", padx=10)

    def login(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get().strip()

        if not login or not password:
            messagebox.showwarning("Ошибка", "Введите логин и пароль!")
            return

        try:
            result = self.users_controller.authenticate(login, password)

            if result:
                role, name = result
                self.success_login(role, name, login)
            else:
                messagebox.showerror("Ошибка", "Неверный логин или пароль!")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Проблема с базой данных:\n{str(e)}")

    def success_login(self, role, name, login):
        messagebox.showinfo("Успешно", f"Добро пожаловать, {name}!\nРоль: {role}")
        self.root.destroy()
        self.open_main_window(role, name, login)

    def open_main_window(self, role, name, login):
        from views.main_window import MainWindow
        root = tk.Tk()
        MainWindow(root, role, name, login)
        root.mainloop()