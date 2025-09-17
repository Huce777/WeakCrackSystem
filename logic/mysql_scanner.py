import mysql.connector
from mysql.connector import Error
from .scanner import Scanner


class MySQLScanner(Scanner):
    def __init__(self, target, port=3306, wordlist=None, result_db=None, username_list=None):
        # Default MySQL usernames
        default_users = ["root", "admin", "mysql", "user"]
        if username_list:
            default_users.extend(username_list)
        super().__init__(target, port, wordlist, result_db, list(set(default_users)))

    def scan(self):
        """Perform MySQL brute force scan"""
        self.running = True
        self.results = []

        for username in self.username_list:
            if not self.running:
                break

            for password in self.wordlist:
                if not self.running:
                    break

                success = False
                try:
                    # Attempt connection
                    conn = mysql.connector.connect(
                        host=self.target,
                        port=self.port,
                        user=username,
                        password=password,
                        connect_timeout=5
                    )

                    if conn.is_connected():
                        success = True
                        conn.close()

                except Error as e:
                    # Check if error is authentication related
                    if "Access denied" not in str(e):
                        # Other error (connection failed, etc.)
                        self.running = False
                        break
                finally:
                    # Save result
                    self._save_result(username, password, success)

                    # Stop early if we found a valid credential
                    if success:
                        break

        self.running = False
        return self.results
