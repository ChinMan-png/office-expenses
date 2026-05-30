import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
from utils.helpers import format_currency
from controllers.norms_controller import NormsController
from controllers.users_controller import UsersController


class NormsWindow:
    def __init__(self, parent, head_name="Руководитель отдела", user_department=None, user_role=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Нормативы по отделам")
        self.window.geometry("1180x720")
        self.window.minsize(1050, 620)
        self.window.resizable(True, True)
        self.head_name = head_name
        self.user_department = user_department
        self.user_role = user_role or "Руководитель отдела"
        self.controller = NormsController()
        self.create_widgets()
        self.load_norms()

    def create_widgets(self):
        title = f"Нормативы — {self.user_department}" if self.user_department else "Нормативы по отделам"
        ttk.Label(self.window, text=title, font=("Arial", 15, "bold")).pack(pady=12)

        columns = ("ID", "Отдел", "Вид расхода", "Лимит (₽)", "Перех. остаток",
                   "Использовано", "Остаток", "Месяц", "Год")
        self.tree = ttk.Treeview(self.window, columns=columns, show="headings", height=22)

        for col in columns:
            self.tree.heading(col, text=col)

        widths = [50, 160, 200, 120, 130, 120, 120, 70, 70]
        for col, w in zip(columns, widths):
            self.tree.column(col, width=w)

        scrollbar = ttk.Scrollbar(self.window, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="top", fill="both", expand=True, padx=20, pady=(0, 10))
        scrollbar.pack(side="right", fill="y")

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(fill="x", padx=20, pady=10)

        ttk.Button(btn_frame, text="✏️ Изменить лимит", command=self.open_edit_norm_dialog, width=22).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="➕ Новый норматив", command=self.add_new_norm, width=22).pack(side="left", padx=4)

        if self.user_role == "Директор":
            self.delete_btn = ttk.Button(btn_frame, text="🗑 Удалить норматив", command=self.delete_norm, width=22)
            self.delete_btn.pack(side="left", padx=4)

        ttk.Button(btn_frame, text="🔄 Пересчитать", command=self.load_norms, width=18).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="📆 Закрыть месяц", command=self.close_month, width=22).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Закрыть окно", command=self.window.destroy, width=18).pack(side="right", padx=4)

    def load_norms(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            self.controller.recalculate_norms()
            norms = self.controller.get_norms()

            for n in norms:
                if self.user_department and n.get("department") != self.user_department:
                    continue

                limit = n.get("limit", 0)
                previous = n.get("previous_balance", 0)
                used = n.get("used", 0)
                remaining = limit + previous - used

                tag = "good" if remaining >= 0 else "bad"

                self.tree.insert("", "end", values=(
                    n.get("id"),
                    n.get("department", "—"),
                    n.get("expense_type"),
                    format_currency(limit),
                    format_currency(previous),
                    format_currency(used),
                    format_currency(remaining),
                    n.get("month"),
                    n.get("year")
                ), tags=(tag,))

            self.tree.tag_configure("good", foreground="green")
            self.tree.tag_configure("bad", foreground="red")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить нормативы:\n{str(e)}")

    def open_edit_norm_dialog(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите норматив!")
            return

        values = self.tree.item(selected[0])['values']
        norm_id = values[0]
        dept = values[1]

        if self.user_department and dept != self.user_department:
            messagebox.showwarning("Доступ запрещён", "Вы можете редактировать только нормативы своего отдела!")
            return

        dialog = tk.Toplevel(self.window)
        dialog.title("Редактирование норматива")
        dialog.geometry("480x360")
        dialog.grab_set()

        ttk.Label(dialog, text=f"Отдел: {dept}\nВид: {values[2]}",
                  font=("Arial", 11, "bold")).pack(pady=12)

        frame = ttk.LabelFrame(dialog, text=" Параметры ", padding=15)
        frame.pack(pady=10, padx=20, fill="x")

        ttk.Label(frame, text="Лимит (₽):").grid(row=0, column=0, sticky="w", pady=6)
        limit_entry = ttk.Entry(frame, width=25)
        limit_entry.grid(row=0, column=1, pady=6, padx=10)
        limit_entry.insert(0, str(values[3]).replace(' ', ''))

        ttk.Label(frame, text="Переходящий остаток:").grid(row=1, column=0, sticky="w", pady=6)
        prev_entry = ttk.Entry(frame, width=25)
        prev_entry.grid(row=1, column=1, pady=6, padx=10)
        prev_entry.insert(0, str(values[4]).replace(' ', ''))

        def save_changes():
            try:
                new_limit = float(limit_entry.get().strip())
                new_prev = float(prev_entry.get().strip() or 0)

                if new_limit <= 0:
                    messagebox.showwarning("Ошибка", "Лимит должен быть больше 0!")
                    return
                if new_prev < 0:
                    messagebox.showwarning("Ошибка", "Переходящий остаток не может быть отрицательным!")
                    return

                if self.controller.update_norm(norm_id, new_limit, new_prev):
                    messagebox.showinfo("Успешно", "Норматив обновлён!")
                    dialog.destroy()
                    self.load_norms()
                else:
                    messagebox.showerror("Ошибка", "Не удалось обновить норматив")
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректные числовые значения!")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

        ttk.Button(dialog, text="💾 Сохранить", command=save_changes).pack(pady=20)

    def add_new_norm(self):
        if self.user_role not in ["Директор", "Руководитель отдела"]:
            messagebox.showwarning("Доступ запрещён", "Только руководители отделов и директор могут добавлять нормативы.")
            return

        dialog = tk.Toplevel(self.window)
        dialog.title("Новый норматив")
        dialog.geometry("520x480")
        dialog.grab_set()

        ttk.Label(dialog, text="Создание нового норматива", font=("Arial", 12, "bold")).pack(pady=10)

        frame = ttk.LabelFrame(dialog, text=" Параметры ", padding=15)
        frame.pack(pady=10, padx=20, fill="x")

        selected_department = None
        if self.user_role == "Директор":
            ttk.Label(frame, text="Отдел:").grid(row=0, column=0, sticky="w", pady=6)
            dept_combo = ttk.Combobox(frame, state="readonly", width=35)
            dept_combo.grid(row=0, column=1, pady=6, padx=10)
            users_ctrl = UsersController()
            departments = users_ctrl.get_departments()
            if departments:
                dept_combo['values'] = departments
                dept_combo.current(0)
            else:
                dept_combo['values'] = ["Отдел ИТ", "Отдел аналитики", "Отдел рекламы", "Отдел найма", "Бухгалтерия"]
                dept_combo.current(0)
            selected_department = dept_combo
            row_offset = 1
        else:
            ttk.Label(frame, text=f"Отдел: {self.user_department}",
                      font=("Arial", 10, "bold"), foreground="blue").grid(row=0, column=0, columnspan=2, pady=6, sticky="w")
            row_offset = 1

        ttk.Label(frame, text="Вид расхода:").grid(row=row_offset, column=0, sticky="w", pady=6)
        expense_combo = ttk.Combobox(frame, state="readonly", width=35)
        expense_combo['values'] = ["Канцелярия", "Программное обеспечение", "Хозяйственные товары",
                                   "Оборудование", "Обучение и сертификация", "Другое"]
        expense_combo.grid(row=row_offset, column=1, pady=6, padx=10)
        expense_combo.current(0)
        row_offset += 1

        ttk.Label(frame, text="Лимит (₽):").grid(row=row_offset, column=0, sticky="w", pady=6)
        limit_entry = ttk.Entry(frame, width=35)
        limit_entry.grid(row=row_offset, column=1, pady=6, padx=10)
        limit_entry.insert(0, "15000")
        row_offset += 1

        ttk.Label(frame, text="Месяц:").grid(row=row_offset, column=0, sticky="w", pady=6)
        month_entry = ttk.Entry(frame, width=35)
        month_entry.grid(row=row_offset, column=1, pady=6, padx=10)
        month_entry.insert(0, str(datetime.now().month))
        row_offset += 1

        ttk.Label(frame, text="Год:").grid(row=row_offset, column=0, sticky="w", pady=6)
        year_entry = ttk.Entry(frame, width=35)
        year_entry.grid(row=row_offset, column=1, pady=6, padx=10)
        year_entry.insert(0, str(datetime.now().year))
        row_offset += 1

        def save():
            try:
                if self.user_role == "Директор":
                    dept = selected_department.get().strip()
                    if not dept:
                        messagebox.showwarning("Ошибка", "Выберите отдел!")
                        return
                else:
                    dept = self.user_department
                    if not dept:
                        messagebox.showwarning("Ошибка", "У вас не указан отдел. Обратитесь к администратору.")
                        return

                expense_type = expense_combo.get()
                limit = float(limit_entry.get().strip())
                month = int(month_entry.get().strip())
                year = int(year_entry.get().strip())

                if limit <= 0:
                    messagebox.showwarning("Ошибка", "Лимит должен быть больше 0!")
                    return
                if month < 1 or month > 12:
                    messagebox.showwarning("Ошибка", "Месяц должен быть от 1 до 12!")
                    return

                existing = self.controller.get_norms()
                for norm in existing:
                    if (norm.get("department") == dept and
                        norm.get("expense_type") == expense_type and
                        norm.get("month") == month and
                        norm.get("year") == year):
                        messagebox.showwarning("Ошибка", f"Норматив для отдела '{dept}' по виду '{expense_type}' на {month:02d}.{year} уже существует!")
                        return

                new_norm = {
                    "id": int(datetime.now().timestamp() * 1000),
                    "department": dept,
                    "expense_type": expense_type,
                    "limit": limit,
                    "previous_balance": 0.0,
                    "used": 0.0,
                    "month": month,
                    "year": year
                }

                if self.controller.add_norm(new_norm):
                    messagebox.showinfo("Успешно", f"Норматив для отдела '{dept}' по виду '{expense_type}' создан!")
                    dialog.destroy()
                    self.load_norms()
                else:
                    messagebox.showerror("Ошибка", "Не удалось создать норматив.")
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректные числовые значения!")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

        ttk.Button(dialog, text="✅ Создать норматив", command=save).pack(pady=20)

    def delete_norm(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите норматив!")
            return

        values = self.tree.item(selected[0])['values']
        norm_id = values[0]
        expense = values[2]

        if not messagebox.askyesno("Удаление", f"Удалить норматив по {expense}?"):
            return

        if self.controller.delete_norm(norm_id):
            messagebox.showinfo("Успешно", "Норматив удалён")
            self.load_norms()
        else:
            messagebox.showerror("Ошибка", "Не удалось удалить норматив")

    def close_month(self):
        current_month = datetime.now().month
        current_year = datetime.now().year

        if messagebox.askyesno("Закрытие месяца",
                               f"Закрыть месяц {current_month:02d}.{current_year}?\n"
                               "Все неиспользованные остатки будут перенесены на следующий месяц.\n"
                               "Это действие необратимо!"):
            if self.controller.close_month(current_month, current_year):
                messagebox.showinfo("Успешно",
                                    f"Месяц {current_month:02d}.{current_year} закрыт.\n"
                                    "Остатки перенесены на следующий месяц.")
                self.load_norms()
            else:
                messagebox.showerror("Ошибка", "Не удалось закрыть месяц.\nВозможно, нет нормативов за текущий месяц.")