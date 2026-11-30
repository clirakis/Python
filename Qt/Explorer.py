"""
 ####################################################################
  Explorer.py

  visual explorer for projects.
  Starting out by replicating some example code. 

  Modified   By   Reason
  --------   --   ------
  29-Nov-26  CBL  Original

  References:
  
  Notes:
  ####################################################################
"""
# My imports
import sys
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    )
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtCore import Qt

class Explorer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Physics Explorer")
        self.resize(350, 200)

        # put a menu bar across the top.
        menu_bar = self.menuBar()

        # Add the canonical file menu
        file_menu = menu_bar.addMenu("&File")
        
        # Edit menu, don't really need this, maybe to change parameters. 
        edit_menu = menu_bar.addMenu("&Edit")

        # add in q actions
        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.StandardKey.New) # Ctrl-N
        new_action.setStatusTip("Create a new file")
        new_action.triggered.connect(lambda: self.label.setText("New File"))

        exit_action = QAction("&E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)

        # add separators to menus
        file_menu.addAction(new_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        # sub menu -
        export_submenu = file_menu.addMenu("Export As")
        export_submenu.addAction("PDF", lambda: self.label.setText("Export as PDF"))
        export_submenu.addAction("CSV", lambda: self.label.setText("Export as CSV"))

        # add checkable item.
        word_wrap_action = QAction("Wor Wrap", self, checkable=True)
        word_wrap_action.toggled.connect(self.on_word_wrap_toggled)
        edit_menu.addAction("word_wrap_action")

        # status bar
        self.statusBar()

        # put some widgets inside the main window.
        self.label = QLabel("A Label:")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Type your name here.")
        self.greet_button = QPushButton("Greet Me")

        # connect some signals.
        self.greet_button.clicked.connect(self.update_greeting)
        self.name_input.returnPressed.connect(self.update_greeting)

        # setup the layout
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.name_input)
        layout.addWidget(self.greet_button)

        # Set the container as the central widget.
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def update_greeting(self):
        name = self.name_input.text().strip()
        if name:
            self.label.setText(f"Hello,{name}!")
        else:
            self.label.setText("Please enter a valid name.")

    def on_word_wrap_toggled(self, checked: bool):
        state = "Enabled" if  checked else "Disabled"
        self.label.setText(f"Word Wrap: {state}")


if __name__ == "__main__":
    # Initialize the application and start the event loop.
    app = QApplication(sys.argv)
    window = Explorer()
    window.show()
    sys.exit(app.exec())



