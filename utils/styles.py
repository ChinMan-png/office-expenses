# utils/styles.py
from tkinter import ttk

def configure_styles():
    style = ttk.Style()
    style.configure("Action.TButton", font=("Arial", 9), padding=6)
    style.configure("Green.TButton", font=("Arial", 11, "bold"), background="#28a745", foreground="black")
    style.configure("Red.TButton", font=("Arial", 11, "bold"), background="#dc3545", foreground="black")
    style.map("Green.TButton", background=[("active", "#218838")])
    style.map("Red.TButton", background=[("active", "#c82333")])
    style.configure("Big.TButton", font=("Arial", 10, "bold"), padding=8)