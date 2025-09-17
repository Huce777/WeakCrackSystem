import tkinter as tk
from tkinter import ttk
from data.result_db import ResultDB


class ResultDisplay(ttk.Frame):
    def __init__(self, parent, db_connection):
        super().__init__(parent)
        self.db = db_connection
        self.result_db = ResultDB(self.db)

        # Create widgets
        self._create_widgets()
        self.load_results()

    def _create_widgets(self):
        """Create UI widgets for result display"""
        # Search frame
        search_frame = ttk.Frame(self)
        search_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(search_frame, text="Filter by target:").pack(side=tk.LEFT, padx=5)
        self.target_filter = ttk.Entry(search_frame, width=20)
        self.target_filter.pack(side=tk.LEFT, padx=5)

        ttk.Button(
            search_frame,
            text="Search",
            command=self.load_results
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            search_frame,
            text="Clear",
            command=self.clear_filter
        ).pack(side=tk.LEFT, padx=5)

        # Results treeview
        columns = ("timestamp", "target", "protocol", "port", "username", "password", "success")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")

        # Define columns
        self.tree.heading("timestamp", text="Time")
        self.tree.heading("target", text="Target")
        self.tree.heading("protocol", text="Protocol")
        self.tree.heading("port", text="Port")
        self.tree.heading("username", text="Username")
        self.tree.heading("password", text="Password")
        self.tree.heading("success", text="Success")

        # Configure column widths
        self.tree.column("timestamp", width=130)
        self.tree.column("target", width=100)
        self.tree.column("protocol", width=80)
        self.tree.column("port", width=50)
        self.tree.column("username", width=100)
        self.tree.column("password", width=100)
        self.tree.column("success", width=70)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def load_results(self):
        """Load results from database"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Get filter value
        target_filter = self.target_filter.get().strip() or None

        # Get results from database
        results = self.result_db.get_results(target=target_filter)

        # Add results to treeview
        for result in results:
            # Format success column
            success = "✓" if result['success'] else "✗"
            self.tree.insert("", tk.END, values=(
                result['timestamp'],
                result['target'],
                result['protocol'],
                result['port'],
                result['username'],
                result['password'],
                success
            ))

    def add_result(self, result):
        """Add a new result to the display"""

        # Run on main thread
        def update_ui():
            success = "✓" if result['success'] else "✗"
            self.tree.insert("", 0, values=(
                result['timestamp'],
                result['target'],
                result['protocol'],
                result['port'],
                result['username'],
                result['password'],
                success
            ))

        self.after(0, update_ui)

    def clear_filter(self):
        """Clear the target filter"""
        self.target_filter.delete(0, tk.END)
        self.load_results()
