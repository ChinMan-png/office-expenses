import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from controllers.purchase_controller import PurchaseController
from controllers.norms_controller import NormsController
from controllers.users_controller import UsersController
from utils.helpers import format_currency

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ReportsWindow:
    def __init__(self, parent, user_role="Руководитель отдела", user_name="", user_department=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Отчёты и контроль остатков")
        self.window.geometry("1180x740")
        self.window.minsize(1050, 650)
        self.window.resizable(True, True)
        self.user_department = user_department
        self.user_role = user_role
        self.user_name = user_name
        self.users_controller = UsersController()
        self.purchase_controller = PurchaseController()
        self.norms_controller = NormsController()
        self.create_widgets()
        self.load_reports()

    def create_widgets(self):
        ttk.Label(self.window, text="Отчёты и контроль остатков",
                  font=("Arial", 15, "bold")).pack(pady=8)

        filter_frame = ttk.LabelFrame(self.window, text=" Фильтры ", padding=10)
        filter_frame.pack(fill="x", padx=15, pady=5)

        self.can_filter_department = (self.user_role in ["Директор", "Бухгалтер"] or
                                      (self.user_role == "Руководитель отдела" and self.user_department == "Бухгалтерия"))

        if self.can_filter_department:
            ttk.Label(filter_frame, text="Отдел:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
            self.department_combo = ttk.Combobox(filter_frame, state="readonly", width=25)
            self.department_combo.grid(row=0, column=1, padx=5, pady=5)
        else:
            ttk.Label(filter_frame, text=f"Отдел: {self.user_department or '—'}",
                      font=("Arial", 10, "bold"), foreground="blue").grid(row=0, column=0, padx=5, pady=5, sticky="w")

        ttk.Label(filter_frame, text="Месяц:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.month_combo = ttk.Combobox(filter_frame, state="readonly", width=12)
        self.month_combo.grid(row=0, column=3, padx=5, pady=5)
        self.month_combo['values'] = [f"{i:02d}" for i in range(1, 13)]
        self.month_combo.set(datetime.now().strftime("%m"))

        ttk.Label(filter_frame, text="Год:").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.year_combo = ttk.Combobox(filter_frame, state="readonly", width=8)
        self.year_combo.grid(row=0, column=5, padx=5, pady=5)
        current_year = datetime.now().year
        self.year_combo['values'] = [str(y) for y in range(current_year - 2, current_year + 2)]
        self.year_combo.set(str(current_year))

        ttk.Button(filter_frame, text="🔍 Применить фильтры",
                   command=self.load_reports).grid(row=0, column=6, padx=15, pady=5)

        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        self.tab_balance = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_balance, text="Контроль остатков")
        self.create_balance_tab()

        self.tab_purchases = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_purchases, text="Отчёт по покупкам")
        self.create_purchases_tab()

        if self.user_role in ["Директор", "Руководитель отдела", "Бухгалтер"]:
            self.tab_graph = ttk.Frame(self.notebook)
            self.notebook.add(self.tab_graph, text="📊 График расходов")
            self.create_graph_tab()

        bottom_frame = ttk.Frame(self.window)
        bottom_frame.pack(side="bottom", fill="x", pady=12, padx=20)

        ttk.Button(bottom_frame, text="🔄 Обновить всё",
                   command=self.load_reports, width=25).pack(side="left", padx=8)
        ttk.Button(bottom_frame, text="Закрыть окно",
                   command=self.window.destroy, width=20).pack(side="right", padx=8)

    def create_balance_tab(self):
        columns = ("Отдел", "Вид расхода", "Лимит", "Перех. остаток",
                   "Использовано", "Остаток", "Статус")
        self.balance_tree = ttk.Treeview(self.tab_balance, columns=columns, show="headings", height=15)
        for col in columns:
            self.balance_tree.heading(col, text=col)
        for col, width in zip(columns, [160, 200, 110, 130, 120, 120, 140]):
            self.balance_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(self.tab_balance, orient="vertical", command=self.balance_tree.yview)
        self.balance_tree.configure(yscrollcommand=scrollbar.set)
        self.balance_tree.pack(side="left", fill="both", expand=True, padx=(10, 0))
        scrollbar.pack(side="right", fill="y")

    def create_purchases_tab(self):
        columns = ("ID", "Дата", "Сотрудник", "Отдел", "Вид расхода", "Сумма", "Статус")
        self.purchase_tree = ttk.Treeview(self.tab_purchases, columns=columns, show="headings", height=15)
        for col in columns:
            self.purchase_tree.heading(col, text=col)
        for col, width in zip(columns, [70, 130, 170, 140, 170, 100, 120]):
            self.purchase_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(self.tab_purchases, orient="vertical", command=self.purchase_tree.yview)
        self.purchase_tree.configure(yscrollcommand=scrollbar.set)
        self.purchase_tree.pack(side="left", fill="both", expand=True, padx=(10, 0))
        scrollbar.pack(side="right", fill="y")

    def create_graph_tab(self):
        control_frame = ttk.Frame(self.tab_graph)
        control_frame.pack(fill="x", padx=10, pady=10)

        ttk.Label(control_frame, text="Показать расходы за год:").pack(side="left", padx=5)
        self.graph_year_combo = ttk.Combobox(control_frame, state="readonly", width=8)
        self.graph_year_combo.pack(side="left", padx=5)
        years = [str(y) for y in range(datetime.now().year - 2, datetime.now().year + 3)]
        self.graph_year_combo['values'] = years
        self.graph_year_combo.set(str(datetime.now().year))

        ttk.Button(control_frame, text="Построить график",
                   command=self.update_graph).pack(side="left", padx=10)

        self.graph_frame = ttk.Frame(self.tab_graph)
        self.graph_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.figure = None
        self.canvas = None
        self.update_graph()

    def update_graph(self):
        if self.can_filter_department:
            dept = self.department_combo.get()
            if not dept or dept == "Все отделы":
                dept = None
        else:
            dept = self.user_department

        try:
            year = int(self.graph_year_combo.get())
        except:
            year = datetime.now().year

        all_purchases = self.purchase_controller.get_all_purchases()
        confirmed = [p for p in all_purchases if p.get("status") == "Подтверждено"]

        monthly_totals = {m: 0.0 for m in range(1, 13)}
        for p in confirmed:
            p_dept = p.get("department")
            if dept and p_dept != dept:
                continue
            date_str = p.get("date", "")
            try:
                d = datetime.strptime(date_str.split()[0], "%d.%m.%Y")
                if d.year == year:
                    monthly_totals[d.month] += p.get("amount", 0)
            except:
                continue

        months = list(range(1, 13))
        amounts = [monthly_totals[m] for m in months]
        month_names = ["Янв", "Фев", "Мар", "Апр", "Май", "Июн",
                       "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"]

        if self.figure:
            self.figure.clear()
        else:
            self.figure = Figure(figsize=(8, 5), dpi=90)

        ax = self.figure.add_subplot(111)
        bars = ax.bar(month_names, amounts, color='skyblue', edgecolor='navy')
        ax.set_xlabel("Месяц")
        ax.set_ylabel("Сумма расходов (₽)")
        title = f"Расходы за {year} год"
        if dept:
            title += f" — отдел «{dept}»"
        else:
            title += " — все отделы"
        ax.set_title(title)
        ax.grid(axis='y', linestyle='--', alpha=0.7)

        for bar, amount in zip(bars, amounts):
            if amount > 0:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                        f"{amount:,.0f}", ha='center', va='bottom', fontsize=8, rotation=45)

        self.figure.tight_layout()

        if self.canvas:
            self.canvas.get_tk_widget().destroy()
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.graph_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def load_reports(self):
        for item in self.balance_tree.get_children():
            self.balance_tree.delete(item)
        for item in self.purchase_tree.get_children():
            self.purchase_tree.delete(item)

        try:
            if self.can_filter_department:
                self.load_departments()
                selected_dept = self.department_combo.get()
                if not selected_dept or selected_dept.strip() == "":
                    selected_dept = "Все отделы"
                    self.department_combo.set(selected_dept)
            else:
                selected_dept = self.user_department

            selected_month = int(self.month_combo.get())
            selected_year = int(self.year_combo.get())

            self.load_balance_report(selected_dept, selected_month, selected_year)
            self.load_purchases_report(selected_dept, selected_month, selected_year)

            if hasattr(self, 'update_graph'):
                self.update_graph()

            self.window.update_idletasks()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{str(e)}")
            import traceback
            traceback.print_exc()

    def load_departments(self):
        try:
            depts = self.users_controller.get_departments()
        except:
            depts = []
        all_depts = ["Все отделы"]
        all_depts.extend(depts)
        current = self.department_combo.get()
        self.department_combo['values'] = all_depts
        if current in all_depts:
            self.department_combo.set(current)
        else:
            self.department_combo.set("Все отделы")

    def load_balance_report(self, filter_dept="Все отделы", filter_month=None, filter_year=None):
        try:
            self.norms_controller.recalculate_norms()
            norms = self.norms_controller.get_norms()
        except Exception as e:
            print(f"Ошибка получения нормативов: {e}")
            return

        for norm in norms:
            # Проверка типа norm (должен быть словарь)
            if not isinstance(norm, dict):
                continue
            try:
                if self.user_role == "Сотрудник":
                    if norm.get("department") != self.user_department:
                        continue
                elif self.user_role == "Руководитель отдела" and self.user_department != "Бухгалтерия":
                    if norm.get("department") != self.user_department:
                        continue
                elif filter_dept != "Все отделы" and norm.get("department") != filter_dept:
                    continue

                if filter_month and norm.get("month") != filter_month:
                    continue
                if filter_year and norm.get("year") != filter_year:
                    continue

                limit = norm.get("limit", 0)
                previous = norm.get("previous_balance", 0)
                used = norm.get("used", 0)
                remaining = limit + previous - used
                status = "В норме" if remaining >= 0 else "Превышение!"
                tag = "good" if remaining >= 0 else "bad"

                self.balance_tree.insert("", "end", values=(
                    norm.get("department", "—"),
                    norm.get("expense_type"),
                    f"{limit:,.0f}".replace(',', ' '),
                    f"{previous:,.0f}".replace(',', ' '),
                    f"{used:,.0f}".replace(',', ' '),
                    f"{remaining:,.0f}".replace(',', ' '),
                    status
                ), tags=(tag,))
            except Exception as e:
                print(f"Ошибка вставки норматива: {e}")
                continue

        self.balance_tree.tag_configure("good", foreground="green")
        self.balance_tree.tag_configure("bad", foreground="red")

    def load_purchases_report(self, filter_dept="Все отделы", filter_month=None, filter_year=None):
        try:
            purchases = self.purchase_controller.get_all_purchases()
        except Exception as e:
            print(f"Ошибка получения покупок: {e}")
            return

        for p in purchases:
            if not isinstance(p, dict):
                continue
            try:
                dept = p.get("department")
                display_dept = dept if dept else "Директор (Администрация)"

                if self.user_role == "Сотрудник":
                    if dept != self.user_department:
                        continue
                elif self.user_role == "Руководитель отдела" and self.user_department != "Бухгалтерия":
                    if dept != self.user_department:
                        continue
                elif filter_dept != "Все отделы" and dept != filter_dept:
                    continue

                date_str = p.get("date", "")
                p_month = p_year = None
                try:
                    if date_str:
                        d = datetime.strptime(date_str.split()[0], "%d.%m.%Y")
                        p_month = d.month
                        p_year = d.year
                except:
                    pass

                if filter_month and p_month is not None and p_month != filter_month:
                    continue
                if filter_year and p_year is not None and p_year != filter_year:
                    continue

                self.purchase_tree.insert("", "end", values=(
                    str(p.get("id", "")),
                    p.get("date", ""),
                    p.get("employee", ""),
                    display_dept,
                    p.get("expense_type", ""),
                    format_currency(p.get('amount', 0)),
                    p.get("status", "На проверке")
                ))
            except Exception as e:
                print(f"Ошибка вставки покупки: {e}")
                continue

        for item in self.purchase_tree.get_children():
            status = self.purchase_tree.item(item)['values'][-1]
            if status == "Подтверждено":
                self.purchase_tree.item(item, tags=("approved",))
            elif status == "Отклонено":
                self.purchase_tree.item(item, tags=("rejected",))

        self.purchase_tree.tag_configure("approved", foreground="green")
        self.purchase_tree.tag_configure("rejected", foreground="red")