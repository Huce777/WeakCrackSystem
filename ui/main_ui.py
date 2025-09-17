import tkinter as tk
from tkinter import ttk, messagebox
import threading
from .target_input import TargetInput
from .protocol_select import ProtocolSelect
from .wordlist_manage import WordlistManage
from .result_display import ResultDisplay
from logic.ssh_scanner import SSHScanner
from logic.mysql_scanner import MySQLScanner
from logic.http_scanner import HTTPScanner
from data.wordlist_db import WordlistDB


class MainUI:
    def __init__(self, root, db_connection):
        self.root = root
        self.db = db_connection
        self.wordlist_db = WordlistDB(self.db)
        self.scanners = []  # To keep track of running scanners

        # Create main layout
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create tabs
        self.scan_tab = ttk.Frame(self.notebook)
        self.results_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.scan_tab, text="Scan")
        self.notebook.add(self.results_tab, text="Results")

        # Initialize UI components
        self._init_scan_tab()
        self._init_results_tab()

        # Load default wordlists
        self._load_default_wordlists()

    def _init_scan_tab(self):
        """Initialize the scan tab with input components"""
        # Create frames
        top_frame = ttk.Frame(self.scan_tab)
        top_frame.pack(fill=tk.X, padx=5, pady=5)

        mid_frame = ttk.Frame(self.scan_tab)
        mid_frame.pack(fill=tk.X, padx=5, pady=5)

        bottom_frame = ttk.Frame(self.scan_tab)
        bottom_frame.pack(fill=tk.X, padx=5, pady=5)

        # Initialize components
        self.target_input = TargetInput(top_frame)
        self.target_input.pack(side=tk.LEFT, padx=5)

        self.protocol_select = ProtocolSelect(mid_frame)
        self.protocol_select.pack(fill=tk.X, padx=5)

        self.wordlist_manage = WordlistManage(mid_frame, self.wordlist_db)
        self.wordlist_manage.pack(fill=tk.X, padx=5, pady=5)

        # Buttons
        self.start_btn = ttk.Button(
            bottom_frame,
            text="Start Scan",
            command=self.start_scan
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(
            bottom_frame,
            text="Stop Scan",
            command=self.stop_scan,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        # Progress bar
        self.progress = ttk.Progressbar(
            bottom_frame,
            orient="horizontal",
            length=100,
            mode="indeterminate"
        )
        self.progress.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=5)

    def _init_results_tab(self):
        """Initialize the results tab"""
        self.result_display = ResultDisplay(self.results_tab, self.db)
        self.result_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _load_default_wordlists(self):
        """Load default wordlists if they exist"""
        default_wordlist = "wordlists/common_weak.txt"
        self.wordlist_db.add_wordlist("Common Weak Passwords", default_wordlist)
        self.wordlist_manage.refresh_wordlists()

    def start_scan(self):
        """Start the scanning process"""
        # Get input values
        target = self.target_input.get_target()
        if not target:
            messagebox.showerror("Error", "Please enter a target")
            return

        selected_protocols = self.protocol_select.get_selected_protocols()
        if not selected_protocols:
            messagebox.showerror("Error", "Please select at least one protocol")
            return

        wordlist_path = self.wordlist_manage.get_selected_wordlist_path()
        if not wordlist_path:
            messagebox.showerror("Error", "Please select a wordlist")
            return

        # Load wordlist
        wordlist = self.wordlist_db.load_wordlist(wordlist_path)
        if not wordlist:
            messagebox.showerror("Error", "Could not load selected wordlist")
            return

        # Update UI state
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.progress.start()

        # Start scanners in separate threads
        from data.result_db import ResultDB
        result_db = ResultDB(self.db)

        for protocol, port in selected_protocols.items():
            if protocol == "ssh":
                scanner = SSHScanner(
                    target,
                    port=port,
                    wordlist=wordlist,
                    result_db=result_db
                )
            elif protocol == "mysql":
                scanner = MySQLScanner(
                    target,
                    port=port,
                    wordlist=wordlist,
                    result_db=result_db
                )
            elif protocol == "http":
                scanner = HTTPScanner(
                    target,
                    port=port,
                    wordlist=wordlist,
                    result_db=result_db
                )

            self.scanners.append(scanner)
            thread = threading.Thread(target=self._run_scanner, args=(scanner,))
            thread.daemon = True
            thread.start()

    def _run_scanner(self, scanner):
        """Run a scanner and update UI when finished"""
        results = scanner.scan()
        for result in results:
            self.result_display.add_result(result)

        # Check if all scanners are done
        if all(not s.running for s in self.scanners):
            self.root.after(0, self._scan_complete)

    def _scan_complete(self):
        """Update UI when all scans are complete"""
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.progress.stop()
        self.scanners = []
        messagebox.showinfo("Complete", "Scan completed")

    def stop_scan(self):
        """Stop all running scanners"""
        for scanner in self.scanners:
            if scanner.running:
                scanner.stop()
        self.scanners = []
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.progress.stop()
