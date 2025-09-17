import tkinter as tk
from tkinter import ttk


class TargetInput(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        # Create widgets
        ttk.Label(self, text="Target (IP/Hostname):").pack(side=tk.LEFT, padx=5)

        self.target_entry = ttk.Entry(self, width=30)
        self.target_entry.pack(side=tk.LEFT, padx=5)
        self.target_entry.insert(0, "localhost")  # Default value

    def get_target(self):
        """Get the entered target"""
        return self.target_entry.get().strip()

    def set_target(self, value):
        """Set the target input field"""
        self.target_entry.delete(0, tk.END)
        self.target_entry.insert(0, value)
