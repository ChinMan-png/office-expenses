import tkinter as tk
from views.auth_window import AuthWindow

if __name__ == "__main__":
    root = tk.Tk()
    app = AuthWindow(root)
    root.mainloop()