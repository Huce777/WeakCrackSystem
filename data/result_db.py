from mysql.connector import Error


class ResultDB:
    def __init__(self, db_connection):
        self.db = db_connection

    def save_result(self, target, protocol, port, username, password, success):
        """Save a single scan result to database"""
        cursor = self.db.get_cursor()
        if not cursor:
            return False

        try:
            query = """
                    INSERT INTO scan_results
                        (target, protocol, port, username, password, success)
                    VALUES (%s, %s, %s, %s, %s, %s) \
                    """
            values = (target, protocol, port, username, password, success)
            cursor.execute(query, values)
            self.db.connection.commit()
            return True
        except Error as e:
            print(f"Error saving result: {e}")
            self.db.connection.rollback()
            return False

    def get_results(self, target=None, protocol=None):
        """Retrieve results with optional filters"""
        cursor = self.db.get_cursor()
        if not cursor:
            return []

        try:
            query = "SELECT * FROM scan_results WHERE 1=1"
            params = []

            if target:
                query += " AND target = %s"
                params.append(target)
            if protocol:
                query += " AND protocol = %s"
                params.append(protocol)

            query += " ORDER BY timestamp DESC"
            cursor.execute(query, params)
            return cursor.fetchall()
        except Error as e:
            print(f"Error retrieving results: {e}")
            return []
