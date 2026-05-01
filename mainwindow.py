# This Python file uses the following encoding: utf-8
import sys

#Qt imports
from PySide6.QtCore import QSize, QPoint, QObject, Signal
from PySide6.QtWidgets import QApplication, QMainWindow, QLabel
from PySide6.QtGui import QTextCursor
from ui_form import Ui_MainWindow

#My classes :)
from DragBox import darken_color, DragBox, InputBox, ComparisonBox, ContainerBox, StartBox, TableSelect, ColumnSelect, LimitBox, DeleteBox
from SQLConnector import SQLConnector, ConnectionDialog


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.connector = SQLConnector()

        # UI setup based on "form.ui" design
        self.setMinimumSize(QSize(400, 300))
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.ui.actionAdd_Connection.triggered.connect(self.open_connection_dialog)

        self.block_storage_layout = self.ui.blockStorageLayout
        self.block_storage_layout.setSpacing(12)
        self.block_storage_layout.setContentsMargins(4, 4, 4, 4)

        self.ui.blockStorageScrollArea.setFixedWidth(200)
        self.ui.blockStorageContents.setContentsMargins(0, 0, 0, 0)

        self.codeAreaWidget = self.ui.codeAreaWidget
        self.codeAreaWidget.setAcceptDrops(True)

        self.results_table = self.ui.resultsTable

        self.console = self.ui.consoleOutput
        self.console.setReadOnly(True)

        # Adding each group of blocks to the storage area
        self.add_storage_group(self.block_storage_layout, "Query Control", "#aec6e8", [
            StartBox(self.connector, self.results_table),
        ])

        self.add_storage_group(self.block_storage_layout, "Clauses", "#aed4ae", [
            ContainerBox("SELECT", color="#aed4ae"),
            DragBox("FROM", color="#aed4ae"),
            ContainerBox("WHERE", color="#aed4ae"),
            DragBox("ORDER BY", color="#aed4ae"),
            DragBox("UNION", color="#aed4ae"),
            DragBox("UNION ALL", color="#aed4ae"),
        ])

        self.add_storage_group(self.block_storage_layout, "Modifiers", "#e8c4a0", [
            DragBox("DISTINCT", color="#e8c4a0"),
            DragBox("AND", color="#e8c4a0"),
            DragBox("OR", color="#e8c4a0"),
            DragBox("NOT", color="#e8c4a0"),
            DragBox("IS NULL", color="#e8c4a0"),
            DragBox("IS NOT NULL", color="#e8c4a0"),
            LimitBox(color="#e8c4a0"),
        ])

        self.add_storage_group(self.block_storage_layout, "Data", "#c4aee8", [
            ColumnSelect(self.connector, color="#c4aee8"),
            TableSelect(self.connector, color="#c4aee8"),
        ])

        self.add_storage_group(self.block_storage_layout, "Values", "#e8e8a0", [
            InputBox(color="#e8e8a0"),
            ComparisonBox(color="#e8e8a0"),
        ])

        self.block_storage_layout.addStretch()

        # Static delete box to remove blocks from the scene
        self.delete_box = DeleteBox(parent=self.codeAreaWidget)
        self.delete_box.move(10, 10)
        self.delete_box.show()

        # Small label to give the user an idea of how to learn more about the system
        self.hint_label = QLabel("Right click on blocks to see what they do", self.codeAreaWidget)
        self.hint_label.setStyleSheet("color: #aaaaaa; font-style: italic; background: transparent; border: none;")
        self.hint_label.adjustSize()
        self.hint_label.move(self.codeAreaWidget.width() - self.hint_label.width() - 10, 10)
        self.hint_label.show()

        self._original_stdout = sys.stdout
        self._original_stderr = sys.stderr

        self.stdout_sig = Signaller()
        self.stdout_sig.text_written.connect(self.update_console)
        self.sterr_sig = ErrorSignaller()
        self.sterr_sig.text_written.connect(self.update_console)

        sys.stdout = self.stdout_sig
        sys.stderr = self.sterr_sig


    # Run the dialogue box and then update the contents of certain boxes when connected
    def open_connection_dialog(self):
        # Open the connection dialog, passing the current connector so it can reuse or replace it
        dlg = ConnectionDialog(self, connector=self.connector)

        # Only refresh UI blocks if a connection was successfully established
        if self.connector.connection and self.connector.connection.open:

            # Update all TableSelect blocks — clear stale options and repopulate with current tables
            for box in self.ui.blockStorageContents.findChildren(TableSelect):
                box.select.clear()
                box.update_selection()

            # Update all ColumnSelect blocks — repopulate the table dropdown first,
            # then refresh the column list to match whichever table is currently selected
            for box in self.ui.blockStorageContents.findChildren(ColumnSelect):
                box.table_select.clear()
                box.table_select.addItems(self.connector.get_tables())
                box.update_selection(box.table_select.currentText())


    def add_storage_group(self, layout, heading, color, boxes):
        label = QLabel(heading)
        label.setStyleSheet(f"""
            background-color: {darken_color(color, factor=0.75)};
            color: white;
            font-weight: bold;
            padding: 4px;
            border-radius: 3px;
            margin-top: 12px;
        """)
        layout.addWidget(label)
        for box in boxes:
            layout.addWidget(box)

    # Update the text box in the UI based an input
    def update_console(self, text):
        self.console.moveCursor(QTextCursor.MoveOperation.End)
        self.console.insertPlainText(text)
        self.console.moveCursor(QTextCursor.MoveOperation.End)


    def closeEvent(self, event):
        # Restore before the window fully closes
        sys.stdout = self._original_stdout
        sys.stderr = self._original_stderr
        super().closeEvent(event)

    def dragEnterEvent(self, e):
        e.accept()

    def dropEvent(self, e):
        if e.mimeData().hasText():
            pos = e.position().toPoint()

            # Only handle the drop if it landed inside the code area widget
            if self.codeAreaWidget.x() < pos.x() < self.codeAreaWidget.x() + self.codeAreaWidget.size().width():

                # Convert the drop position to the code area's local coordinate space
                pos = self.codeAreaWidget.mapFrom(self, pos)

                # Extract block identity and color from the mime payload
                title = e.mimeData().text()
                color_data = e.mimeData().data("application/x-block-color")
                color = color_data.data().decode() if color_data and not color_data.isEmpty() else "#f0f0f0"

                # Instantiate the correct block type based on the dragged block's title
                match title:
                    case "Start":
                        new_box = StartBox(connector=self.connector, table=self.results_table, parent=self.codeAreaWidget)
                    case "Input":
                        new_box = InputBox(parent=self.codeAreaWidget)
                    case "Comparison":
                        new_box = ComparisonBox(parent=self.codeAreaWidget)
                    case "SELECT" | "WHERE":
                        # Both clause types share the generic ContainerBox
                        new_box = ContainerBox(title=title, parent=self.codeAreaWidget)
                    case "LIMIT":
                        new_box = LimitBox(parent=self.codeAreaWidget)
                    case "Table":
                        new_box = TableSelect(connector=self.connector, parent=self.codeAreaWidget)
                    case "Column":
                        new_box = ColumnSelect(connector=self.connector, parent=self.codeAreaWidget)
                        # Immediately populate the table dropdown so column options are ready
                        new_box.table_select.clear()
                        new_box.table_select.addItems(self.connector.get_tables())
                        new_box.update_selection(new_box.table_select.currentText())
                    case "Delete":
                        # Delete blocks are storage-only and should never be dropped into the code area
                        return
                    case _:
                        # Fallback for any generic labeled block
                        new_box = DragBox(title=title, parent=self.codeAreaWidget, color=color)

                new_box.adjustSize()

                # Centre the block on the cursor rather than placing it by its top-left corner
                pos -= QPoint(new_box.width() // 2, new_box.height() // 2)
                new_box.move(pos)  # Note: called twice — second call is redundant

                # Mark the block as belonging to the code area so drag behaviour differs from storage
                new_box.setInCodeArea(True)
                new_box.show()

            e.accept()


    def showEvent(self, event):
        # Ensure the default show behaviour (rendering, signals, etc.) still runs
        super().showEvent(event)

        # Recalculate the label's size in case its text has changed since last shown
        self.hint_label.adjustSize()

        # Pin the hint label to the top-right corner of the code area with a 10px margin
        self.hint_label.move(
            self.codeAreaWidget.width() - self.hint_label.width() - 10,
            10
        )


# A QObject wrapper that converts writes into Qt signals,
# allowing stdout to be redirected into the GUI
class Signaller(QObject):
    text_written = Signal(str)

    def write(self, text):
        # Suppress empty writes (e.g. newline flushes) to avoid noise in the UI
        if text:
            self.text_written.emit(str(text))

    def flush(self):
        # Required to satisfy the file-like interface; no buffering so nothing to flush
        pass


# Variant for stderr — emits all text including empty strings,
# since error output should never be silently swallowed
class ErrorSignaller(Signaller):
    def write(self, text):
        self.text_written.emit(str(text))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet("background-color: #f0f0f0; border: 2px solid #555;")
    screen = app.primaryScreen()
    scale = screen.devicePixelRatio()

    #print("Scale factor:", scale)

    widget = MainWindow()
    widget.show()
    sys.exit(app.exec())
