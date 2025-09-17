from mysql.connector import Error

class ConfigDB:
    def __init__(self, db_connection):
        self.db = db_connection

    def set_config(self, key, value):
        """Set or update a configuration value"""
        cursor = self.db.get_cursor()
        if not cursor:
            return False

        try:
            # Insert or update configuration
            query = """
            INSERT INTO configurations (config_key, config_value)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE config_value = %s
            """
            cursor.execute(query, (key, value, value))
            self.db.connection.commit()
            return True
        except Error as e:
            print(f"Error setting config: {e}")
            self.db.connection.rollback()
            return False

    def get_config(self, key, default=None):
        """Get a configuration value"""
        cursor = self.db.get_cursor()
        if not cursor:
            return default

        try:
            query = "SELECT config_value FROM configurations WHERE config_key = %s"
            cursor.execute(query, (key,))
            result = cursor.fetchone()
            return result['config_value'] if result else default
        except Error as e:
            print(f"Error getting config: {e}")
            return default
