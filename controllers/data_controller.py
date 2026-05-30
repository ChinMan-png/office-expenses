from utils import data_io
from tkinter import filedialog, messagebox
import tkinter as tk


class DataController:
    @staticmethod
    def export_json(parent):
        filepath = filedialog.asksaveasfilename(
            parent=parent,
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            success, msg = data_io.export_json(filepath)
            if success:
                messagebox.showinfo("Успех", msg)
            else:
                messagebox.showerror("Ошибка", msg)

    @staticmethod
    def import_json(parent):
        filepath = filedialog.askopenfilename(
            parent=parent,
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            success, msg = data_io.import_json(filepath)
            if success:
                messagebox.showinfo("Успех", msg)
            else:
                messagebox.showerror("Ошибка", msg)

    @staticmethod
    def export_purchases_csv(parent):
        filepath = filedialog.asksaveasfilename(
            parent=parent,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filepath:
            success, msg = data_io.export_purchases_csv(filepath)
            if success:
                messagebox.showinfo("Успех", msg)
            else:
                messagebox.showerror("Ошибка", msg)

    @staticmethod
    def export_norms_csv(parent):
        filepath = filedialog.asksaveasfilename(
            parent=parent,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filepath:
            success, msg = data_io.export_norms_csv(filepath)
            if success:
                messagebox.showinfo("Успех", msg)
            else:
                messagebox.showerror("Ошибка", msg)

    @staticmethod
    def export_report_txt(parent):
        filepath = filedialog.asksaveasfilename(
            parent=parent,
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            success, msg = data_io.export_report_txt(filepath)
            if success:
                messagebox.showinfo("Успех", msg)
            else:
                messagebox.showerror("Ошибка", msg)

    @staticmethod
    def create_backup(parent):
        success, msg = data_io.create_backup()
        if success:
            messagebox.showinfo("Успех", msg)
        else:
            messagebox.showerror("Ошибка", msg)