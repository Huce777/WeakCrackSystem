import mysql.connector
from mysql.connector import Error


class Database:
    def __init__(self, host="localhost", database="weak_password_test",
                 user="root", password="root"):  # Default phpStudy credentials
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.connection = None

    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password
            )
            if self.connection.is_connected():
                db_info = self.connection.get_server_info()
                print(f"Connected to MySQL Server version {db_info}")
                return True
        except Error as e:
            print(f"Error connecting to database: {e}")
            # Create database if it doesn't exist
            if "Unknown database" in str(e):
                self._create_database()
                return self.connect()
        return False

    def _create_database(self):
        """Create the main database if it doesn't exist"""
        try:
            temp_conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            cursor = temp_conn.cursor()
            cursor.execute(f"CREATE DATABASE {self.database}")
            print(f"Database {self.database} created successfully")
            temp_conn.close()
        except Error as e:
            print(f"Error creating database: {e}")

    def create_tables(self):
        """Create necessary tables in the database"""
        if not self.connection:
            if not self.connect():
                return False

        try:
            cursor = self.connection.cursor()

            # Results table
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS scan_results
                           (
                               id
                               INT
                               AUTO_INCREMENT
                               PRIMARY
                               KEY,
                               target
                               VARCHAR
                           (
                               255
                           ) NOT NULL,
                               protocol VARCHAR
                           (
                               50
                           ) NOT NULL,
                               port INT,
                               username VARCHAR
                           (
                               100
                           ) NOT NULL,
                               password VARCHAR
                           (
                               100
                           ) NOT NULL,
                               success BOOLEAN NOT NULL,
                               timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                               )
                           """)

            # Wordlists table
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS wordlists
                           (
                               id
                               INT
                               AUTO_INCREMENT
                               PRIMARY
                               KEY,
                               name
                               VARCHAR
                           (
                               100
                           ) NOT NULL,
                               file_path VARCHAR
                           (
                               255
                           ) NOT NULL,
                               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                               UNIQUE
                           (
                               file_path
                           )
                               )
                           """)

            # Configurations table
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS configurations
                           (
                               id
                               INT
                               AUTO_INCREMENT
                               PRIMARY
                               KEY,
                               config_key
                               VARCHAR
                           (
                               50
                           ) NOT NULL UNIQUE,
                               config_value VARCHAR
                           (
                               255
                           ) NOT NULL
                               )
                           """)

            self.connection.commit()
            print("Tables created/verified successfully")
            return True
        except Error as e:
            print(f"Error creating tables: {e}")
            return False

    def get_cursor(self):
        """Get a database cursor"""
        if self.connection and self.connection.is_connected():
            return self.connection.cursor(dictionary=True)
        return None
