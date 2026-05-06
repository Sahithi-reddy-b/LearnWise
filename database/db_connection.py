import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()


class DatabaseConnection:
    """Singleton database connection handler"""

    _instance = None
    _connection = None

    def _new_(cls):
        if cls._instance is None:
            cls.instance = super(DatabaseConnection, cls).new_(cls)
        return cls._instance

    def get_connection(self):
        """Get or create database connection"""
        try:
            if self._connection is None or not self._connection.is_connected():
                self._connection = mysql.connector.connect(
                    host=os.getenv('DB_HOST', 'localhost'),
                    user=os.getenv('DB_USER', 'root'),
                    password=os.getenv('DB_PASSWORD', 'Sahithi@2005'),
                    database=os.getenv('DB_NAME', 'course_db'),
                    port=int(os.getenv('DB_PORT', 3306)),
                    autocommit=False
                )
            return self._connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            raise

    def close_connection(self):
        """Close database connection"""
        if self._connection and self._connection.is_connected():
            self._connection.close()
            self._connection = None

    def execute_query(self, query, params=None, fetch=False, fetchone=False):
        """Execute a query with parameters"""
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params or ())

            if fetch:
                result = cursor.fetchone() if fetchone else cursor.fetchall()
                cursor.close()
                return result

            connection.commit()
            last_id = cursor.lastrowid
            cursor.close()
            return last_id
        except Error as e:
            print(f"Error executing query: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if cursor:
                cursor.close()

    def execute_many(self, query, params_list):
        """Execute multiple queries with parameter lists"""
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.executemany(query, params_list)
            connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error executing batch query: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if cursor:
                cursor.close()


# Global database instance
db = DatabaseConnection()