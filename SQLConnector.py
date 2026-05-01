import sys

from PySide6.QtGui import QStandardItemModel, QStandardItem
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QVBoxLayout, QLineEdit

import pymysql
import pymysql.cursors

from Node import Node

class SQLConnector:
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.query = ""

    def connect(self, host, port, user, password, database):
        try:
            print(f"Connecting to {host}")
            self.connection = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=database,
                cursorclass=pymysql.cursors.Cursor
            )
            self.cursor = self.connection.cursor()
            print("Connected successfully")
            return True
        except pymysql.Error as err:
            print(f"Connection Error: {err}", file=sys.stderr)
            return False

    def set_query(self, node: Node):
        # Iterate through children of the given node and add their command to the query
        nodes = node.get_all_children()
        query_elements = []
        for i in nodes:
            query_elements.append(i.Command())

        self.query = " ".join(query_elements)
        print(self.query)


    def get_table_model(self):
        if not self.connection or not self.connection.open:
            print("Must be connected to run a query")
            return None
        try:
            self.cursor.execute(self.query)
            self.query = ""
            # Fetch data and column names
            rows = self.cursor.fetchall()
            columns = [desc[0] for desc in self.cursor.description]

            # Create a model for the QTableView
            model = QStandardItemModel(len(rows), len(columns))
            model.setHorizontalHeaderLabels(columns)

            # Add data to the model
            for row_idx, row_data in enumerate(rows):
                for col_idx, cell_value in enumerate(row_data):
                    item = QStandardItem(str(cell_value))
                    model.setItem(row_idx, col_idx, item)
            print("Table created from query")
            return model
        except pymysql.Error as err:
            self.show_sql_error(err, self.query)
            return None

    # Returns a list of table names in the database.
    def get_tables(self):
        if not self.connection or not self.connection.open:
            print("Must be conencted to run a query")
            return None
        try:
            self.cursor.execute("SHOW TABLES")
            return [table[0] for table in self.cursor.fetchall()]
        except pymysql.Error as err:
            self.show_sql_error(err)
            return []

    # Returns a list of column names in a given table
    def get_columns(self, table_name):
        if not self.connection or not self.connection.open:
            print("Must be connected to run a query")
            return []
        if not table_name or table_name.strip() == "":
            return []
        try:
            self.cursor.execute(f"DESCRIBE {table_name}")
            return [column[0] for column in self.cursor.fetchall()]
        except pymysql.Error as err:
            self.show_sql_error(err)
            return []

    # Takes an SQL error and outputs a more helpful message to the user
    def show_sql_error(self, err, query_text=None):
        error_map = {
            1064: "Syntax Error: The query you entered is not valid.",
            1146: "Table Missing: The table you are trying to access doesn't exist.",
            1054: "Unknown Column: One of the column names you typed is incorrect.",
            1142: "Permission Denied: You don't have the rights to run this command.",
            1045: "Access Denied: Your connection to the database was lost or rejected.",
            1216: "Foreign Key Constraint: This action violates a link to another table.",
            2003: "Can't connect to MySQL server"
        }
        msg = error_map.get(err.args[0], f"Error {err.args[0]}")
        print(msg, file=sys.stderr)


    # Closes the SQL connection at the end of the session
    def close(self):
        if self.connection and self.connection.open:
            self.cursor.close()
            self.connection.close()


# Dialogue window to ask the user for connection details
class ConnectionDialog(QDialog):
    def __init__(self, parent=None, connector: SQLConnector=None):
        super().__init__(parent)
        self.connector = connector

        self.setWindowTitle("Setup a connection")

        QBtn = (
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )

        self.buttonBox = QDialogButtonBox(QBtn)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

        layout = QVBoxLayout()

        message = QLabel("Enter the connection details")
        hostname_label = QLabel("Host:")
        hostname_entry = QLineEdit()
        port_label = QLabel("Port:")
        port_entry = QLineEdit()
        user_label = QLabel("Username:")
        SQL_user_entry = QLineEdit()
        password_label = QLabel("Password")
        SQL_password_entry = QLineEdit()
        database_label = QLabel("Database")
        database_entry = QLineEdit()

        input_box = [message,hostname_label,hostname_entry,port_label,port_entry,user_label,SQL_user_entry, password_label,SQL_password_entry, database_label, database_entry]

        for widget in input_box:
            layout.addWidget(widget)
            #print('added')

        layout.addWidget(self.buttonBox)
        self.setLayout(layout)

        if self.exec():
            self.connector.connect(
                    database=database_entry.text(),
                    user=SQL_user_entry.text(),
                    password=SQL_password_entry.text(),
                    port=port_entry.text(),
                    host=hostname_entry.text(),
            )
