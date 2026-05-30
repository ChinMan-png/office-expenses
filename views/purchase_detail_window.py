import tkinter as tk
from tkinter import ttk, messagebox
from controllers.purchase_controller import PurchaseController
from utils.helpers import format_currency


class PurchaseDetailWindow:
    def __init__(self, parent, purchase_id, current_user_role, current_user_department, refresh_callback=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Детали покупки")
        self.window.geometry("620x580")
        self.window.resizable(False, False)

        self.purchase_id = purchase_id
        self.current_user_role = current_user_role
        self.current_user_department = current_user_department
        self.refresh_callback = refresh_callback
        self.controller = PurchaseController()

        self.purchase = self.controller.get_purchase_by_id(purchase_id)
        if not self.purchase:
            messagebox.showerror("Ошибка", "Покупка не найдена")
            self.window.destroy()
            return

        self.create_widgets()

    def create_widgets(self):
        ttk.Label(self.window, text=f"Покупка №{self.purchase_id}", font=("Arial", 16, "bold")).pack(pady=15)

        frame = ttk.LabelFrame(self.window, text=" Информация ", padding=15)
        frame.pack(pady=10, padx=20, fill="x")

        fields = [
            ("ID:", self.purchase.get("id")),
            ("Дата:", self.purchase.get("date")),
            ("Сотрудник:", self.purchase.get("employee")),
            ("Отдел:", self.purchase.get("department") if self.purchase.get("department") else "Администрация"),
            ("Вид расхода:", self.purchase.get("expense_type")),
            ("Сумма:", format_currency(self.purchase.get("amount", 0))),
            ("Статус:", self.purchase.get("status")),
            ("Описание:", self.purchase.get("description")),
            ("Комментарий:", self.purchase.get("comment", ""))
        ]

        for i, (label, value) in enumerate(fields):
            ttk.Label(frame, text=label, font=("Arial", 10, "bold")).grid(row=i, column=0, sticky="w", pady=5, padx=5)
            ttk.Label(frame, text=value, wraplength=380, font=("Arial", 10)).grid(row=i, column=1, sticky="w", pady=5, padx=10)

        can_approve = False
        if self.current_user_role == "Директор":
            can_approve = True
        elif self.current_user_role == "Руководитель отдела" and self.current_user_department == "Бухгалтерия":
            can_approve = True
        elif self.current_user_role == "Бухгалтер":
            purchase_dept = self.purchase.get("department")
            if purchase_dept != self.current_user_department:
                can_approve = True

        if can_approve and self.purchase.get("status") == "На проверке":
            btn_frame = ttk.Frame(self.window)
            btn_frame.pack(pady=25)

            style = ttk.Style()
            style.configure("Green.TButton", font=("Arial", 11, "bold"), background="#28a745", foreground="black")
            style.configure("Red.TButton", font=("Arial", 11, "bold"), background="#dc3545", foreground="black")
            style.map("Green.TButton", background=[("active", "#218838")])
            style.map("Red.TButton", background=[("active", "#c82333")])

            approve_btn = ttk.Button(btn_frame, text="✅ Подтвердить покупку", command=self.approve_purchase, width=25, style="Green.TButton")
            approve_btn.pack(side="left", padx=15, pady=5)

            reject_btn = ttk.Button(btn_frame, text="❌ Отклонить покупку", command=self.reject_purchase, width=22, style="Red.TButton")
            reject_btn.pack(side="left", padx=15, pady=5)

        close_btn = ttk.Button(self.window, text="Закрыть", command=self.window.destroy, width=15)
        close_btn.pack(pady=15)

    def approve_purchase(self):
        if messagebox.askyesno("Подтверждение", "Подтвердить эту покупку?"):
            if self.controller.update_purchase_status(self.purchase_id, "Подтверждено"):
                messagebox.showinfo("Успешно", "Покупка подтверждена!")
                if self.refresh_callback:
                    self.refresh_callback()
                self.window.destroy()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить статус")

    def reject_purchase(self):
        if messagebox.askyesno("Отклонение", "Отклонить эту покупку?"):
            if self.controller.update_purchase_status(self.purchase_id, "Отклонено"):
                messagebox.showinfo("Успешно", "Покупка отклонена!")
                if self.refresh_callback:
                    self.refresh_callback()
                self.window.destroy()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить статус")