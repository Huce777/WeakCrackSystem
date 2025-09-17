import tkinter as tk
from tkinter import ttk, filedialog
import os


class WordlistManage(ttk.LabelFrame):
    def __init__(self, parent, wordlist_db):
        super().__init__(parent, text="Wordlist Management")
        self.wordlist_db = wordlist_db
        self.selected_wordlist = tk.StringVar()

        # Create widgets
        self._create_widgets()
        self.refresh_wordlists()

    def _create_widgets(self):
        """Create UI widgets"""
        # Wordlist selection
        ttk.Label(self, text="Select Wordlist:").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=5
        )

        self.wordlist_combo = ttk.Combobox(
            self, textvariable=self.selected_wordlist, state="readonly"
        )
        self.wordlist_combo.grid(
            row=0, column=1, sticky=tk.EW, padx=5, pady=5
        )

        # Buttons
        self.add_btn = ttk.Button(
            self, text="Add Wordlist", command=self.add_wordlist
        )
        self.add_btn.grid(row=0, column=2, padx=5, pady=5)

        # Configure grid weights
        self.grid_columnconfigure(1, weight=1)

    def refresh_wordlists(self):
        """Refresh the wordlist dropdown"""
        wordlists = self.wordlist_db.get_wordlists()
        self.wordlist_combo['values'] = [w['name'] for w in wordlists]
        if wordlists:
            self.selected_wordlist.set(wordlists[0]['name'])

    def add_wordlist(self):
        """Add a new wordlist file"""
        file_path = filedialog.askopenfilename(
            title="Select Wordlist File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )

        if file_path:
            # Get filename as wordlist name
            name = os.path.splitext(os.path.basename(file_path))[0]
            if self.wordlist_db.add_wordlist(name, file_path):
                self.refresh_wordlists()

    def get_selected_wordlist_path(self):
        """Get the path of the selected wordlist"""
        selected_name = self.selected_wordlist.get()
        if not selected_name:
            return None

        wordlists = self.wordlist_db.get_wordlists()
        for wl in wordlists:
            if wl['name'] == selected_name:
                return wl['file_path']
        return None
