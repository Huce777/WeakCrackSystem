import os
from mysql.connector import Error

class WordlistDB:
    def __init__(self, db_connection):
        self.db = db_connection

    def add_wordlist(self, name, file_path):
        """Add a new wordlist to the database"""
        if not os.path.exists(file_path):
            print(f"Wordlist file not found: {file_path}")
            return False

        cursor = self.db.get_cursor()
        if not cursor:
            return False

        try:
            query = """
            INSERT INTO wordlists (name, file_path)
            VALUES (%s, %s)
            """
            cursor.execute(query, (name, file_path))
            self.db.connection.commit()
            print(f"Added wordlist: {name}")
            return True
        except Error as e:
            if "Duplicate entry" in str(e):
                print(f"Wordlist already exists: {file_path}")
            else:
                print(f"Error adding wordlist: {e}")
            self.db.connection.rollback()
            return False

    def get_wordlists(self):
        """Get all available wordlists"""
        cursor = self.db.get_cursor()
        if not cursor:
            return []

        try:
            cursor.execute("SELECT * FROM wordlists")
            return cursor.fetchall()
        except Error as e:
            print(f"Error retrieving wordlists: {e}")
            return []

    def load_wordlist(self, file_path):
        """Load passwords from a wordlist file"""
        passwords = []
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    password = line.strip()
                    if password:
                        passwords.append(password)
            print(f"Loaded {len(passwords)} passwords from {file_path}")
            return passwords
        except Exception as e:
            print(f"Error loading wordlist: {e}")
            return []
