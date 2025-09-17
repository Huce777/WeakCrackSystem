import tkinter as tk
from ui.main_ui import MainUI
from data.db import Database


def main():
    # Initialize database connection
    db = Database()
    db.connect()
    db.create_tables()  # Create necessary tables if they don't exist

    # Start main application UI
    root = tk.Tk()
    root.title("弱口令破解系统")
    root.geometry("1000x700")
    app = MainUI(root, db)
    root.mainloop()


if __name__ == "__main__":
    main()
