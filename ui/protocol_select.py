import tkinter as tk
from tkinter import ttk


class ProtocolSelect(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text="Protocols to Scan")

        # Protocol variables
        self.ssh_var = tk.BooleanVar(value=True)
        self.mysql_var = tk.BooleanVar(value=True)
        self.http_var = tk.BooleanVar(value=True)

        # Port entries
        self.ssh_port = tk.StringVar(value="22")
        self.mysql_port = tk.StringVar(value="3306")
        self.http_port = tk.StringVar(value="80")

        # Create widgets
        self._create_checkbox("SSH", self.ssh_var, self.ssh_port, 0)
        self._create_checkbox("MySQL", self.mysql_var, self.mysql_port, 1)
        self._create_checkbox("HTTP", self.http_var, self.http_port, 2)

    def _create_checkbox(self, label, var, port_var, row):
        """Helper method to create protocol checkboxes with port inputs"""
        frame = ttk.Frame(self)
        frame.grid(row=row, column=0, sticky=tk.W, padx=5, pady=2)

        ttk.Checkbutton(frame, text=label, variable=var).pack(side=tk.LEFT)
        ttk.Label(frame, text="Port:").pack(side=tk.LEFT, padx=(10, 5))
        ttk.Entry(frame, textvariable=port_var, width=6).pack(side=tk.LEFT)

    def get_selected_protocols(self):
        """Get dictionary of selected protocols with their ports"""
        protocols = {}

        if self.ssh_var.get():
            try:
                protocols["ssh"] = int(self.ssh_port.get())
            except ValueError:
                pass

        if self.mysql_var.get():
            try:
                protocols["mysql"] = int(self.mysql_port.get())
            except ValueError:
                pass

        if self.http_var.get():
            try:
                protocols["http"] = int(self.http_port.get())
            except ValueError:
                pass

        return protocols
