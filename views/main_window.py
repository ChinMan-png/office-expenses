import tkinter as tk
from tkinter import ttk, messagebox
from utils.constants import *
from utils.styles import configure_styles
from utils.helpers import center_window

class MainWindow:
    def __init__(self, root, role, full_name, login):
        self.root = root
        self.role = role
        self.full_name = full_name
        self.login = login
        self.department = None

        self.dm = None
        self.load_user_department()

        self.root.title(f"Учёт внутриофисных расходов — {role}")
        self.root.geometry(f"{MAIN_WINDOW_WIDTH}x{MAIN_WINDOW_HEIGHT}")
        self.root.minsize(*MAIN_WINDOW_MINSIZE)
        center_window(self.root, MAIN_WINDOW_WIDTH, MAIN_WINDOW_HEIGHT)

        self.create_widgets()

    def load_user_department(self):
        try:
            from models.data_manager import DataManager
            self.dm = DataManager()
            self.department = self.dm.get_user_department(self.login)
        except:
            self.department = None

    def create_widgets(self):
        configure_styles()  # применение общих стилей

        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text=self.full_name, font=("Arial", 12, "bold")).pack(pady=(0, 2))
        ttk.Label(main_frame, text=self.role, foreground="blue").pack(pady=(0, 15))
        ttk.Separator(main_frame, orient="horizontal").pack(fill="x", pady=8)

        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        buttons = []
        if self.role == ROLE_EMPLOYEE:
            buttons = [
                ("📦 Мои покупки", self.open_my_purchases),
                ("🛒 Новая покупка", self.open_new_purchase),
                ("📉 Отчёты по расходам", self.open_reports),
                ("🔑 Сменить пароль", self.open_change_password)
            ]
        elif self.role == ROLE_HEAD:
            buttons = [
                ("📦 Мои покупки", self.open_my_purchases),
                ("🛒 Новая покупка", self.open_new_purchase),
                ("📊 Нормативы отдела", self.open_norms),
                ("📈 Отчёты по отделу", self.open_reports),
                ("👤+ Регистрация сотрудника", self.open_register),
                ("👥 Управление сотрудниками", self.open_user_management),
                ("🔑 Сменить пароль", self.open_change_password)
            ]
            if self.department == "Бухгалтерия":
                buttons.insert(2, ("📋 Все покупки", self.open_all_purchases))
        elif self.role == ROLE_ACCOUNTANT:
            buttons = [
                ("🛒 Новая покупка", self.open_new_purchase),
                ("📋 Все покупки", self.open_all_purchases),
                ("📈 Отчёты по расходам", self.open_reports),
                ("🔑 Сменить пароль", self.open_change_password)
            ]
        elif self.role == ROLE_DIRECTOR:
            buttons = [
                ("👤+ Регистрация сотрудника", self.open_register),
                ("👥 Управление сотрудниками", self.open_user_management),
                ("🛒 Новая покупка", self.open_new_purchase),
                ("📋 Все покупки", self.open_all_purchases),
                ("📊 Нормативы", self.open_norms),
                ("📈 Отчёты", self.open_reports),
                ("📁 Импорт / Экспорт", self.open_import_export),
                ("📀 Создать резервную копию", self.create_backup),
                ("🔑 Сменить пароль", self.open_change_password)
            ]

        row, col = 0, 0
        for text, cmd in buttons:
            btn = ttk.Button(buttons_frame, text=text, command=cmd, style="Action.TButton", width=26)
            btn.grid(row=row, column=col, padx=6, pady=3, sticky="ew")
            col += 1
            if col > 1:
                col = 0
                row += 1

        buttons_frame.columnconfigure(0, weight=1)
        buttons_frame.columnconfigure(1, weight=1)

        ttk.Separator(main_frame, orient="horizontal").pack(fill="x", pady=15)
        exit_btn = ttk.Button(main_frame, text="🚪 Выход из системы", command=self.logout,
                              style="Action.TButton", width=26)
        exit_btn.pack(pady=(5, 0))

    # ---------- МЕТОДЫ ОТКРЫТИЯ ОКОН ----------
    def open_my_purchases(self):
        from views.my_purchases_window import MyPurchasesWindow
        MyPurchasesWindow(self.root, self.full_name)

    def open_new_purchase(self):
        from views.new_purchase_window import NewPurchaseWindow
        dept = None if self.role == "Директор" else self.department
        NewPurchaseWindow(self.root, self.full_name, dept)

    def open_all_purchases(self):
        from views.all_purchases_window import AllPurchasesWindow
        AllPurchasesWindow(self.root, self.full_name, self.role, self.department)

    def open_norms(self):
        from views.norms_window import NormsWindow
        NormsWindow(self.root, self.full_name, self.department, self.role)

    def open_reports(self):
        from views.reports_window import ReportsWindow
        ReportsWindow(self.root, self.role, self.full_name, self.department)

    def open_register(self):
        from views.register_window import RegisterWindow
        RegisterWindow(self.root, self.role, self.department)

    def open_user_management(self):
        from views.user_management_window import UserManagementWindow
        UserManagementWindow(self.root, self.role, self.department, self.login)

    def open_import_export(self):
        from views.import_export_window import ImportExportWindow
        ImportExportWindow(self.root)

    def create_backup(self):
        from controllers.data_controller import DataController
        DataController.create_backup(self.root)

    def logout(self):
        if messagebox.askyesno("Выход из системы", "Выйти из аккаунта?"):
            self.root.destroy()
            self.open_auth_window()

    def open_auth_window(self):
        from views.auth_window import AuthWindow
        root = tk.Tk()
        AuthWindow(root)
        root.mainloop()

    def open_change_password(self):
        from views.change_password_window import ChangePasswordWindow
        ChangePasswordWindow(self.root, self.login, self.full_name)