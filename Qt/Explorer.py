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
from PyQt6.QtCore import Qt

class Explorer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Physics Explorer")
        self.resize(350, 200)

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


if __name__ == "__main__":
    # Initialize the application and start the event loop.
    app = QApplication(sys.argv)
    window = Explorer()
    window.show()
    sys.exit(app.exec())



