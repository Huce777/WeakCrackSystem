from abc import ABC, abstractmethod
import time

class Scanner(ABC):
    def __init__(self, target, port, wordlist, result_db, username_list=None):
        self.target = target
        self.port = port
        self.wordlist = wordlist
        self.result_db = result_db
        self.username_list = username_list or ["admin", "root", "user"]
        self.results = []
        self.running = False

    @abstractmethod
    def scan(self):
        """Abstract method to perform the actual scan"""
        pass

    def stop(self):
        """Stop the current scan"""
        self.running = False

    def _save_result(self, username, password, success):
        """Save scan result to database and local results list"""
        result = {
            "target": self.target,
            "protocol": self.__class__.__name__.lower().replace("scanner", ""),
            "port": self.port,
            "username": username,
            "password": password,
            "success": success,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.results.append(result)
        self.result_db.save_result(
            self.target,
            result["protocol"],
            self.port,
            username,
            password,
            success
        )
        return result
