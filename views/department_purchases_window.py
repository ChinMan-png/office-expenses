import tkinter as tk
from tkinter import ttk, messagebox
from controllers.purchase_controller import PurchaseController
from utils.helpers import format_currency, truncate_text


class DepartmentPurchasesWindow:
    def __init__(self, parent, department, head_name, role):
        self.window = tk.Toplevel(parent)
        self.window.title(f"Покупки отдела: {department}")
        self.window.geometry("920x680")
        self.window.minsize(900, 550)
        self.department = department
        self.head_name = head_name
        self.controller = PurchaseController()
        self.create_widgets()
        self.load_purchases()

    def create_widgets(self):
        ttk.Label(self.window, text=f"Покупки отдела «{self.department}» (ожидают проверки)",
                  font=("Arial", 15, "bold")).pack(pady=10)

        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill="both", expand=True, padx=15, pady=5)

        columns = ("ID", "Дата", "Сотрудник", "Вид расхода", "Сумма", "Описание")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)

        self.tree.column("ID", width=70)
        self.tree.column("Дата", width=110)
        self.tree.column("Сотрудник", width=200)
        self.tree.column("Вид расхода", width=160)
        self.tree.column("Сумма", width=100)
        self.tree.column("Описание", width=350)

        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        bottom_frame = ttk.Frame(self.window)
        bottom_frame.pack(side="bottom", fill="x", pady=15, padx=20)

        ttk.Button(bottom_frame, text="✅ ПОДТВЕРДИТЬ ПОКУПКУ",
                   command=self.approve_purchase, width=25).pack(side="left", padx=8, pady=5)

        ttk.Button(bottom_frame, text="❌ ОТКЛОНИТЬ ПОКУПКУ",
                   command=self.reject_purchase, width=25).pack(side="left", padx=8, pady=5)

        ttk.Button(bottom_frame, text="🔄 Обновить список",
                   command=self.load_purchases, width=18).pack(side="left", padx=8, pady=5)

        ttk.Button(bottom_frame, text="Закрыть окно",
                   command=self.window.destroy, width=18).pack(side="right", padx=8, pady=5)

    def load_purchases(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            all_purchases = self.controller.get_all_purchases()
            dept_purchases = [p for p in all_purchases
                              if p.get("department") == self.department and p.get("status") == "На проверке"]

            for p in dept_purchases:
                self.tree.insert("", "end", values=(
                    p.get("id", ""),
                    p.get("date", ""),
                    p.get("employee", ""),
                    p.get("expense_type", ""),
                    format_currency(p.get('amount', 0)),
                    truncate_text(p.get("description", ""), 60)
                ))

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{str(e)}")

    def approve_purchase(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите покупку!")
            return

        if messagebox.askyesno("Подтверждение", "Подтвердить выбранную покупку?"):
            self.change_status(selected[0], "Подтверждено")

    def reject_purchase(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите покупку!")
            return

        if messagebox.askyesno("Отклонение", "Отклонить выбранную покупку?"):
            self.change_status(selected[0], "Отклонено")

    def change_status(self, item_id, new_status):
        purchase_id = self.tree.item(item_id)['values'][0]

        try:
            if self.controller.update_purchase_status(purchase_id, new_status):
                messagebox.showinfo("Успешно", f"Покупка №{purchase_id} — {new_status}")
                self.load_purchases()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить статус покупки")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))