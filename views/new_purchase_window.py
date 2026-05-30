import tkinter as tk
from tkinter import ttk, messagebox
from controllers.purchase_controller import PurchaseController
from controllers.norms_controller import NormsController
from utils.helpers import format_currency, validate_positive_number


class NewPurchaseWindow:
    def __init__(self, parent, employee_name, department=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Новая покупка")
        self.window.geometry("680x620")
        self.window.resizable(False, False)

        self.employee_name = employee_name
        self.department = department
        self.controller = PurchaseController()
        self.norms_controller = NormsController()

        self.create_widgets()

    def create_widgets(self):
        ttk.Label(self.window, text="Оформление новой покупки",
                  font=("Arial", 14, "bold")).pack(pady=15)

        frame = ttk.LabelFrame(self.window, text=" Информация о покупке ", padding=15)
        frame.pack(pady=10, padx=20, fill="x")

        ttk.Label(frame, text="Вид расхода:").grid(row=0, column=0, sticky="w", pady=8)
        self.expense_type = ttk.Combobox(frame, width=40, state="readonly")
        self.expense_type['values'] = ("Канцелярия", "Программное обеспечение",
                                       "Хозяйственные товары", "Оборудование",
                                       "Обучение и сертификация", "Другое")
        self.expense_type.grid(row=0, column=1, pady=8, padx=10)
        self.expense_type.current(0)
        self.expense_type.bind("<<ComboboxSelected>>", self.update_balance_info)

        self.balance_frame = ttk.LabelFrame(self.window, text=" Текущий остаток по нормативу ", padding=12)
        self.balance_frame.pack(pady=8, padx=20, fill="x")
        self.balance_label = ttk.Label(self.balance_frame, text="Выберите вид расхода...",
                                       font=("Arial", 10), foreground="gray")
        self.balance_label.pack(pady=8)

        ttk.Label(frame, text="Сумма (руб):").grid(row=1, column=0, sticky="w", pady=8)
        self.amount_entry = ttk.Entry(frame, width=40)
        self.amount_entry.grid(row=1, column=1, pady=8, padx=10)

        ttk.Label(frame, text="Описание:").grid(row=2, column=0, sticky="w", pady=8)
        self.description_entry = ttk.Entry(frame, width=40)
        self.description_entry.grid(row=2, column=1, pady=8, padx=10)

        # Новое поле "Комментарий"
        ttk.Label(frame, text="Комментарий:").grid(row=3, column=0, sticky="w", pady=8)
        self.comment_entry = ttk.Entry(frame, width=40)
        self.comment_entry.grid(row=3, column=1, pady=8, padx=10)

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(pady=20)

        ttk.Button(btn_frame, text="Отправить на проверку",
                   command=self.submit_purchase, width=30).pack(side="left", padx=15)
        ttk.Button(btn_frame, text="Отмена",
                   command=self.window.destroy, width=15).pack(side="left", padx=10)

        dept_text = self.department if self.department else "Администрация (Директор)"
        info = ttk.Label(self.window,
                         text=f"Сотрудник: {self.employee_name}\nОтдел: {dept_text}",
                         foreground="blue", font=("Arial", 10))
        info.pack(pady=10)

        self.update_balance_info()

    def update_balance_info(self, event=None):
        expense_type = self.expense_type.get()
        if not expense_type:
            self.balance_label.config(text="Выберите вид расхода...", foreground="gray")
            return

        if not self.department:
            self.balance_label.config(text="Директор — проверка норматива отключена", foreground="gray")
            return

        balance = self.norms_controller.get_available_balance(self.department, expense_type)
        if balance:
            available = balance["available"]
            color = "green" if available >= 0 else "red"
            text = f"Лимит: {balance['limit']:,.2f} ₽\nИспользовано: {balance['used']:,.2f} ₽\nДоступно: {available:,.2f} ₽"
            self.balance_label.config(text=text, foreground=color)
        else:
            self.balance_label.config(text="Норматив не найден для данного вида расхода", foreground="orange")

    def submit_purchase(self):
        expense_type = self.expense_type.get()
        amount_str = self.amount_entry.get().strip()
        description = self.description_entry.get().strip()
        comment = self.comment_entry.get().strip()

        if not amount_str or not description:
            messagebox.showwarning("Ошибка", "Заполните Сумму и Описание!")
            return

        try:
            amount = float(amount_str)
            if not validate_positive_number(amount):
                raise ValueError
        except:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
            return

        if self.department:
            check = self.norms_controller.check_norm_limit(self.department, expense_type, amount)
            if not check.get("allowed", False):
                messagebox.showwarning("Превышение лимита", check.get("message", "Норматив не найден"))
                return

        result = self.controller.create_purchase(
            employee_name=self.employee_name,
            department=self.department,
            expense_type=expense_type,
            amount=amount,
            description=description,
            comment=comment  # передаём комментарий
        )

        if result["success"]:
            messagebox.showinfo("Успешно", result["message"])
            self.window.destroy()
        else:
            messagebox.showwarning("Ошибка", result["message"])