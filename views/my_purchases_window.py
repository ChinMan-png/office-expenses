import tkinter as tk
from tkinter import ttk, messagebox
from controllers.purchase_controller import PurchaseController
from utils.helpers import format_currency, truncate_text


class MyPurchasesWindow:
    def __init__(self, parent, employee_name):
        self.window = tk.Toplevel(parent)
        self.window.title("Мои покупки")
        self.window.geometry("950x580")
        self.window.minsize(800, 500)

        self.employee_name = employee_name
        self.controller = PurchaseController()

        self.create_widgets()
        self.load_purchases()

    def create_widgets(self):
        ttk.Label(self.window, text=f"Мои покупки — {self.employee_name}",
                  font=("Arial", 14, "bold")).pack(pady=10)

        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("ID", "Дата", "Вид расхода", "Сумма", "Статус", "Описание")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column("ID", width=60)
        self.tree.column("Дата", width=120)
        self.tree.column("Вид расхода", width=160)
        self.tree.column("Сумма", width=100)
        self.tree.column("Статус", width=110)
        self.tree.column("Описание", width=350)

        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", self.on_double_click)

        bottom_frame = ttk.Frame(self.window)
        bottom_frame.pack(side="bottom", fill="x", pady=10)

        style = ttk.Style()
        style.configure("Big.TButton", font=("Arial", 10, "bold"), padding=8)

        ttk.Button(bottom_frame, text="📄 Открыть выбранную покупку",
                   command=self.open_selected_purchase, width=30, style="Big.TButton").pack(side="left", padx=10)
        ttk.Button(bottom_frame, text="🔄 Обновить", command=self.load_purchases, width=15).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="Закрыть", command=self.window.destroy, width=15).pack(side="left", padx=5)

    def load_purchases(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        my_purchases = self.controller.get_user_purchases(self.employee_name)
        if not my_purchases:
            self.tree.insert("", "end", values=("", "Покупок пока нет", "", "", "", ""))
            return

        for p in my_purchases:
            status = p.get("status", "На проверке")
            tag = "approved" if status == "Подтверждено" else "rejected" if status == "Отклонено" else "pending"
            self.tree.insert("", "end", values=(
                p.get("id", ""),
                p.get("date", ""),
                p.get("expense_type", ""),
                format_currency(p.get("amount", 0)),
                status,
                truncate_text(p.get("description", ""), 60)
            ), tags=(tag,))

        self.tree.tag_configure("approved", foreground="green")
        self.tree.tag_configure("rejected", foreground="red")
        self.tree.tag_configure("pending", foreground="orange")

    def on_double_click(self, event):
        self.open_selected_purchase()

    def open_selected_purchase(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите покупку!")
            return
        purchase_id = self.tree.item(selected[0])['values'][0]
        from views.purchase_detail_window import PurchaseDetailWindow
        # Для "Мои покупки" пользователь не может менять статус, передаём роль "Сотрудник"
        PurchaseDetailWindow(self.window, purchase_id, "Сотрудник", None, self.load_purchases)