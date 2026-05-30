import tkinter as tk
from tkinter import ttk, messagebox
from controllers.purchase_controller import PurchaseController
from utils.helpers import format_currency


class AllPurchasesWindow:
    def __init__(self, parent, current_user_name, current_user_role, current_user_department):
        self.window = tk.Toplevel(parent)
        self.window.title("Все покупки")
        self.window.geometry("1000x650")
        self.window.minsize(900, 550)

        self.current_user_name = current_user_name
        self.current_user_role = current_user_role
        self.current_user_department = current_user_department
        self.controller = PurchaseController()

        self.create_widgets()
        self.load_all_purchases()

    def create_widgets(self):
        ttk.Label(self.window, text="Все покупки", font=("Arial", 15, "bold")).pack(pady=10)

        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("ID", "Дата", "Сотрудник", "Отдел", "Сумма", "Статус")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column("ID", width=80)
        self.tree.column("Дата", width=130)
        self.tree.column("Сотрудник", width=200)
        self.tree.column("Отдел", width=150)
        self.tree.column("Сумма", width=120)
        self.tree.column("Статус", width=120)

        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", self.on_double_click)

        bottom_frame = ttk.Frame(self.window)
        bottom_frame.pack(side="bottom", fill="x", pady=10, padx=20)

        style = ttk.Style()
        style.configure("Big.TButton", font=("Arial", 10, "bold"), padding=8)

        ttk.Button(bottom_frame, text="📄 Открыть выбранную покупку",
                   command=self.open_selected_purchase, width=30, style="Big.TButton").pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="🔄 Обновить список",
                   command=self.load_all_purchases, width=20).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="Закрыть окно",
                   command=self.window.destroy, width=18).pack(side="right", padx=5)

    def load_all_purchases(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        purchases = self.controller.get_all_purchases()
        for p in purchases:
            status = p.get("status", "На проверке")
            tag = "approved" if status == "Подтверждено" else "rejected" if status == "Отклонено" else "pending"
            department = p.get("department") if p.get("department") else "Администрация"
            self.tree.insert("", "end", values=(
                p.get("id", ""),
                p.get("date", ""),
                p.get("employee", ""),
                department,
                format_currency(p.get("amount", 0)),
                status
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
        PurchaseDetailWindow(self.window, purchase_id, self.current_user_role, self.current_user_department, self.load_all_purchases)