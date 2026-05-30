import tkinter as tk
from tkinter import ttk
from controllers.data_controller import DataController


class ImportExportWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Импорт / Экспорт данных")
        self.window.geometry("500x450")
        self.window.resizable(False, False)
        self.window.grab_set()  # модальное окно

        self.parent = parent
        self.create_widgets()

    def create_widgets(self):
        ttk.Label(self.window, text="Импорт и экспорт данных",
                  font=("Arial", 14, "bold")).pack(pady=15)

        frame = ttk.LabelFrame(self.window, text=" Доступные операции ", padding=15)
        frame.pack(pady=10, padx=20, fill="x")

        style = ttk.Style()
        style.configure("Action.TButton", font=("Arial", 10), padding=8)

        buttons = [
            ("📤 Экспорт данных в JSON", self.export_json),
            ("📥 Импорт данных из JSON", self.import_json),
            ("📎 Экспорт покупок в CSV", self.export_purchases_csv),
            ("📊 Экспорт нормативов в CSV", self.export_norms_csv),
            ("📄 Экспорт отчёта в TXT", self.export_report_txt),
            ("❌ Закрыть окно", self.window.destroy)
        ]

        for text, cmd in buttons:
            btn = ttk.Button(frame, text=text, command=cmd, style="Action.TButton", width=35)
            btn.pack(pady=6)

    def export_json(self):
        DataController.export_json(self.parent)

    def import_json(self):
        DataController.import_json(self.parent)

    def export_purchases_csv(self):
        DataController.export_purchases_csv(self.parent)

    def export_norms_csv(self):
        DataController.export_norms_csv(self.parent)

    def export_report_txt(self):
        DataController.export_report_txt(self.parent)