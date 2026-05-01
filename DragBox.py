import sys

from PySide6.QtCore import Qt, QMimeData
from PySide6.QtGui import QDrag, QPixmap, QIntValidator
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSizePolicy,
    QGroupBox,QPushButton, QLineEdit, QComboBox, QTableView, QToolTip
)

from SQLConnector import SQLConnector
from Node import Node

def darken_color(hex_color, factor=0.7):
    hex_color = hex_color.lstrip("#")
    r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    r, g, b = int(r * factor), int(g * factor), int(b * factor)
    return f"#{r:02x}{g:02x}{b:02x}"

class DragBox(QGroupBox):
    def __init__(self, title, parent=None, color="#f0f0f0"):
        super().__init__(title, parent)
        self.color = color
        border_color = darken_color(color)
        self.setStyleSheet(f"""
            QGroupBox {{
                background-color: {color};
                border: 2px solid {border_color};
                border-radius: 4px;
            }}
            QLineEdit {{
                background-color: white;
                border: 1px solid {border_color};
                border-radius: 2px;
            }}
            QComboBox {{
                background-color: white;
                border: 1px solid {border_color};
                border-radius: 2px;
            }}
        """)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)

        self.setFixedWidth(75)
        self.setFixedHeight(30)

        self.Node = Node(self)
        self.drag_start_pos = None
        self.in_code_area = False

        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(5,11,5,11)
        self.setLayout(self.layout)


    # Check if this box's co-ordinates overlap with another box's
    def get_block_below(self):
        parent = self.parent()
        # Have to check every block in the scene
        for child in parent.findChildren(DragBox):
            if child is self:
                continue

            dx = abs(self.x() - child.x())
            dy = abs(self.y() - (child.y() + child.height()))

            if dx < 40 and dy < 30:
                return child

        return None

    # Check if this box's co-ordinates are directly below another box's
    def get_block_inside(self):
        parent = self.parent()
        for child in parent.findChildren(ContainerBox):
            if child is self:
                continue

            self_center_x = self.x() + self.width() // 2
            self_center_y = self.y() + self.height() // 2

            if (child.x() < self_center_x < child.x() + child.width() and
                child.y() < self_center_y < child.y() + child.height()):
                return child

        return None

    # Update the contaner height of a parent ContainerBox
    def update_parent_container(self, exclude=None):
        node = self.Node
        while node.previous is not None:
            if isinstance(node.previous.data, ContainerBox):
                node.previous.data.update_container_height(exclude=exclude)
                return
            node = node.previous


    # Move this block and all of its children
    def move_stack(self, dx, dy):
        self.raise_()
        self.move(self.x() + dx, self.y() + dy)

        if self.Node.next:
            self.Node.next.data.move_stack(dx, dy)


    # Display the associated tooltip
    def contextMenuEvent(self, e):
        QToolTip.showText(e.globalPos(), self.get_description())
        e.accept()


    # Prevent interactign with the box's inputs when it is not in the code area
    def showEvent(self, e):
        super().showEvent(e)
        if not self.in_code_area:
            for child in self.findChildren(QWidget):
                child.setEnabled(False)


    # Handle begining to drag a box that is already in the scene, handling removing it from its parents
    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            e.ignore()
            return

        if e.button() == Qt.LeftButton:
            # Bring box to the front
            self.raise_()

            # Save starting point for use when dragging
            self.drag_start_pos = e.position().toPoint()

            if self.Node.previous:
                self.update_parent_container(exclude=self)

                # Updating linked list structure

                previous = self.Node.previous

                # Adjust the references in nodes before and after this node (may cause a bug)
                if self.Node.next:
                    previous.next = self.Node.next
                    self.Node.next.previous = previous
                else:
                    # Remove this node from
                    if isinstance(previous.data, ContainerBox):
                        if previous.child and previous.child.data == self:
                            previous.child = None
                        else:
                            previous.next = None
                    else:
                        previous.next = None

                self.Node.previous = None


    # Handle dropping a box, differing for if the box is inside a ContainerBox or below a Box
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.RightButton:
            e.ignore()
            return
        # Try to find blocks near itself
        other_inside = self.get_block_inside()
        other_below = self.get_block_below()

        # Branch for snapping inside ContainerBox (needs priority to feel better for the user)
        if other_inside:
            if isinstance(other_inside, ContainerBox):
                new_x = other_inside.x() + 20

                # If this is the first node being added, set the references for the new linked list
                if other_inside.Node.child is None:
                    other_inside.Node.child = self.Node
                    self.Node.previous = other_inside.Node

                    # Set y position based on the height of the container
                    new_y = other_inside.y() + ContainerBox.CHILD_OFFSET_TOP
                else:
                    # Attach node to the end of the internal linked list
                    last = other_inside.Node.child.get_last_node()
                    last.next = self.Node
                    self.Node.previous = last
                    # Set y position based on the height of the container
                    new_y = last.data.y() + last.data.height() + ContainerBox.CHILD_SPACING

                # Update node's parent
                node = self.Node
                while node is not None:
                    node.parent = other_inside.Node
                    node = node.next

                # Update the height of the container
                other_inside.update_container_height()
                self.raise_()
                self.move(new_x, new_y)

                # re-adjust every box in the container
                node = self.Node
                last = self
                while node.next is not None:
                    box = node.next.data
                    box.move(last.x(), last.y() + last.height())
                    last = box
                    node = node.next

        # Branch for snapping below another Box
        elif other_below:
            if other_below.Node.next == None:
                # Get new position of the box based on the last box in the chain
                last = other_below.Node.get_last_node()
                new_x = last.data.x()
                new_y = last.data.y() + last.data.height()

                # Attach to the linked list
                last.next = self.Node
                self.Node.previous = last

                # Move the box below the bottom box
                self.move(new_x, new_y)
                nodes = self.Node.get_all_children()

                # Snap the box's children to the new chain
                last = self.Node
                for box in nodes:
                    new_x = last.data.x()
                    new_y = last.data.y() + last.data.height()

                    box.move(new_x, new_y)
                    last = box.Node

                self.update_parent_container()

    # Handling dragging a block - works differently if the block is in the storage area or code area
    def mouseMoveEvent(self, e):
        # Don't process drag if no starting position has been recorded
        if self.drag_start_pos is None:
            return

        if e.buttons() == Qt.MouseButton.LeftButton:
            # --- Block is in the code area: move it freely within the canvas ---
            if self.in_code_area:
                # Calculate new position based on how far the mouse has moved since drag started
                new_pos = self.pos() + e.position().toPoint() - self.drag_start_pos
                dx = new_pos.x() - self.x()
                dy = new_pos.y() - self.y()

                # Move this block and any blocks stacked/connected to it
                self.move_stack(dx, dy)

                # Check if the block is hovering over a DeleteBox (trash zone)
                parent = self.parent()
                for child in parent.findChildren(DeleteBox):
                    # Use the center of this block for the overlap check
                    child_center_x = self.x() + self.width() // 2
                    child_center_y = self.y() + self.height() // 2

                    # If the block's center is inside the DeleteBox bounds, trigger deletion
                    if (child.x() < child_center_x < child.x() + child.width() and
                        child.y() < child_center_y < child.y() + child.height()):
                        child.delete_other(self)
                return

            # --- Block is in the storage area: initiate a Qt drag-and-drop operation ---
            drag = QDrag(self)
            mime = QMimeData()

            # Encode the block's identity and color into the mime payload
            mime.setText(self.title())
            mime.setData("application/x-block-color", self.color.encode())
            drag.setMimeData(mime)

            # Render the block as a pixmap to use as the drag cursor image
            pixmap = QPixmap(self.size())
            self.render(pixmap)
            drag.setPixmap(pixmap)

            # Execute the drag as a copy action (original stays in storage)
            drag.exec(Qt.DropAction.CopyAction)


    def setInCodeArea(self, value: bool):
        self.in_code_area = value
        for child in self.findChildren(QWidget):
            child.setEnabled(value)

    def get_description(self):
        descriptions = {
            "FROM": "Specifies the table to query data from.",
            "ORDER BY": "Sorts the results by a column, ascending by default.",
            "UNION": "Combines results of two queries, removing duplicates.",
            "UNION ALL": "Combines results of two queries, keeping duplicates.",
            "DISTINCT": "Removes duplicate rows from the results.",
            "AND": "Combines conditions; all must be true.",
            "OR": "Combines conditions; at least one must be true.",
            "NOT": "Negates a condition.",
            "IS NULL": "Checks if a value is NULL.",
            "IS NOT NULL": "Checks if a value is not NULL.",
        }
        return descriptions.get(self.title(), "No description available.")

    def Command(self):
        return self.title()



class StartBox(DragBox):
    def __init__(self, connector: SQLConnector, table: QTableView, parent=None, color="#5a7fa8"):
        super().__init__(title="Start", parent=parent, color=color)
        self.setFixedWidth(150)
        self.setFixedHeight(50)

        self.connector = connector
        self.table = table

        button = QPushButton(text="Run Query")
        self.layout.addWidget(button)

        self.setLayout(self.layout)

        button.clicked.connect(self.run_query)

    # Run an SQL query using the connector and giving itself as the starting point
    def run_query(self):
        if self.Node.next == None:
            print("Cannot run an empty query", file=sys.stderr)
            return

        self.connector.set_query(self.Node)
        print("Setting table")
        self.table.setModel(self.connector.get_table_model())

    # Prevent start from being attach to a block
    def mouseReleaseEvent(self, e):
        pass

    def get_description(self):
        return "Entry point for the query. Press 'Run Query' to execute."

    def Command(self):
        print("Start block in wrong place")
        return ""


class ContainerBox(DragBox):
    CHILD_OFFSET_TOP = 8    # gap from container top to first child
    CHILD_SPACING = 4

    def __init__(self, title, parent=None, color="#aed4ae"):
        super().__init__(title, parent, color=color)
        self.setFixedWidth(150)
        self.setMinimumHeight(60)
        self.layout.setContentsMargins(20,11,0,11)


    def move_stack(self, dx, dy):
        # Move this container and any blocks chained after it (next siblings)
        self.move(self.x() + dx, self.y() + dy)

        if self.Node.next:
            self.Node.next.data.move_stack(dx, dy)

        # Separately move the internal child chain by the same delta
        if self.Node.child:
            self.Node.child.data.move_stack(dx, dy)


    def update_container_height(self, exclude=None):
        # --- Pass 1: Recalculate and set this container's height ---
        if self.Node.child:
            # Start with the top padding; the +8 accounts for bottom padding
            total_height = self.CHILD_OFFSET_TOP + 8
            curr = self.Node.child
            while curr:
                # Skip the excluded block (e.g. one currently being dragged out)
                if curr.data is not exclude:
                    total_height += curr.data.height() + self.CHILD_SPACING
                curr = curr.next
            # Enforce a minimum height of 60px even if children are small/absent
            self.setFixedHeight(max(60, total_height))
        else:
            # No children: collapse to the minimum height
            self.setFixedHeight(60)

        # --- Pass 2: Reposition children vertically inside this container ---
        if self.Node.child:
            # Children start below the container's top padding
            expected_y = self.y() + self.CHILD_OFFSET_TOP
            curr = self.Node.child
            while curr:
                if curr.data is not exclude:
                    # Stack each child directly below the previous one
                    curr.data.move(curr.data.x(), expected_y)
                    expected_y += curr.data.height() + self.CHILD_SPACING
                curr = curr.next

        # --- Pass 3: Shift all blocks that follow this container in the sequence ---
        if self.Node.next:
            # The first sibling should sit flush against the bottom of this container
            expected_y = self.y() + self.height()
            node = self.Node.next
            while node is not None:
                box = node.data
                dy = expected_y - box.y()
                # Move the sibling to its new y, preserving its horizontal position
                box.move(box.x(), expected_y)
                # If the sibling is itself a container and has shifted, reposition its children too
                if isinstance(box, ContainerBox) and dy != 0:
                    box.reposition_children()
                expected_y += box.height() + self.CHILD_SPACING
                node = node.next


    def reposition_children(self):
        if self.Node.child:
            # Start stacking children just below this container's top padding
            expected_y = self.y() + self.CHILD_OFFSET_TOP
            curr = self.Node.child
            while curr:
                # Move child to its correct y, preserving its horizontal position
                curr.data.move(curr.data.x(), expected_y)

                # If the child is itself a container, recursively reposition its
                # own children so nested blocks stay in sync with the new position
                if isinstance(curr.data, ContainerBox):
                    curr.data._reposition_children()

                # Advance y by this child's height plus the gap before the next one
                expected_y += curr.data.height() + self.CHILD_SPACING
                curr = curr.next

    def get_description(self):
        descriptions = {
            "SELECT": "Chooses which columns to include in the results.",
            "WHERE": "Filters rows based on one or more conditions.",
        }
        return descriptions.get(self.title(), "A container block that holds child blocks.")

    def Command(self):
        inner_commands = []
        curr = self.Node.child
        while curr:
            inner_commands.append(curr.data.Command())
            curr = curr.next

        sep = ", " if self.title() == "SELECT" else " "
        return f"{self.title()} {sep.join(inner_commands)}"# This Python file uses the following encoding: utf-8



class TableSelect(DragBox):
    def __init__(self, connector: SQLConnector, parent=None, color="#c4aee8"):
        super().__init__(title="Table", parent=parent, color=color)
        self.setFixedWidth(150)
        self.setFixedHeight(50)

        self.connector = connector
        self.select = QComboBox()
        # Default display if there is no connection
        if not self.connector.connection or not self.connector.connection.open:
            self.select.addItem("Table")
        else:
            # Gets a list of all of the tables in the database and adds it to the drop-down
            self.select.addItems(self.connector.get_tables())

        self.layout.addWidget(self.select)

    def update_selection(self):
        self.select.addItems(self.connector.get_tables())

    def get_description(self):
        return "Specifies which table to pull data from."

    def Command(self):
        return self.select.currentText()

class ColumnSelect(DragBox):
    def __init__(self, connector: SQLConnector, parent=None, color="#c4aee8"):
        super().__init__(title="Column", parent=parent, color=color)

        self.setFixedWidth(150)
        self.setFixedHeight(80)

        self.connector = connector

        self.table_select = QComboBox()

        self.table_select.addItem("Table")
        self.table_select.currentTextChanged.connect(self.update_selection)

        self.column_select = QComboBox()
        self.update_selection(self.table_select.currentText())

        self.layout.addWidget(self.table_select)
        self.layout.addWidget(self.column_select)

    def update_selection(self, table):
        # Clear any previously populated column options
        self.column_select.clear()

        if not self.connector.connection or not self.connector.connection.open:
            # No active database connection — show a placeholder instead of real columns
            self.column_select.addItem("Column")
        elif not table or table == "Table":
            # A connection exists but no valid table has been selected yet — show placeholder
            self.column_select.addItem("Column")
        else:
            # Valid connection and table — populate the dropdown with the table's actual columns
            self.column_select.addItems(self.connector.get_columns(table))

    def get_description(self):
        return "Selects a specific column from a table."

    def Command(self):
        return self.column_select.currentText()


class InputBox(DragBox):
    def __init__(self, parent = None, color="#e8e8a0"):
        super().__init__(title="Input", parent=parent, color=color)

        self.setFixedWidth(150)
        self.setFixedHeight(50)

        self.input = QLineEdit()

        self.layout.addWidget(self.input)

    def get_description(self):
        return "A free-text value to use in your query."

    def Command(self):
        return self.input.text()


class ComparisonBox(DragBox):
    def __init__(self, parent=None, color="#e8e8a0"):
        super().__init__(title="Comparison", parent=parent, color=color)

        self.setFixedWidth(180)
        self.setFixedHeight(50)

        # Horizontal layout for Column + Operator + Value
        h_layout = QHBoxLayout()
        self.col_input = QLineEdit()
        self.col_input.setPlaceholderText("Value 1")

        # SQL only supports a few comparators
        self.operator_combo = QComboBox()
        self.operator_combo.addItems(["=", "!=", ">", "<", "LIKE", "IN"])

        self.val_input = QLineEdit()
        self.val_input.setPlaceholderText("Value 2")

        h_layout.addWidget(self.col_input)
        h_layout.addWidget(self.operator_combo)
        h_layout.addWidget(self.val_input)

        self.layout.addLayout(h_layout)

    def get_description(self):
        return "Compares two values using an operator (=, >, LIKE, etc.)."

    def Command(self):
        return f"{self.col_input.text()} {self.operator_combo.currentText()} '{self.val_input.text()}'"


class LimitBox(DragBox):
    def __init__(self, parent=None, color="#e8c4a0"):
        super().__init__(title="LIMIT", parent=parent, color=color)
        self.setFixedWidth(150)
        self.setFixedHeight(50)

        self.command_modifier = QLineEdit()
        self.command_modifier.setValidator(QIntValidator(0, 99999999))
        self.command_modifier.setPlaceholderText("Count")

        self.layout.addWidget(self.command_modifier)
        self.setLayout(self.layout)

    def get_description(self):
        return "Restricts the number of rows returned by the query."

    def Command(self):
        return f"LIMIT {self.command_modifier.text()}"


class DeleteBox(DragBox):
    def __init__(self, parent=None):
        super().__init__(title="Delete", parent=parent, color="#e87070")
        self.setFixedWidth(100)
        self.setFixedHeight(50)
        self.in_code_area = True

    def delete_other(self, other):
        # Detach from linked list before deleting
        if other.Node.previous:
            prev = other.Node.previous
            if other.Node.next:
                prev.next = other.Node.next
                other.Node.next.previous = prev
            else:
                if isinstance(prev.data, ContainerBox):
                    if prev.child and prev.child.data == other:
                        prev.child = None
                else:
                    prev.next = None
            other.update_parent_container(exclude=other)

        # Detach any blocks chained below this one
        if other.Node.next:
            other.Node.next.previous = None
            other.Node.next = None

        other.hide()
        other.deleteLater()

    def mouseReleaseEvent(self, e):
        pass
    # Prevent the delete box itself from being dragged moved
    def mouseMoveEvent(self, e):
        pass

    def mousePressEvent(self, e):
        pass

    def get_description(self):
        return "Drop a block here to delete it."

    def Command():
        pass
