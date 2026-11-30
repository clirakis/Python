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
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QSplitter,
    QLabel,
    )
import numpy as np
import pyqtgraph as pg


from PyQt6.QtGui import QAction, QKeySequence

class Explorer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Physics Explorer")
        self.resize(1000, 700)
        self.CreateMenuBar()
        self.CreateStatusBar()
        self.CreateCentralWidget()
        # test data
        self.TestImage()

    def CreateMenuBar(self):
        """
        @brief Create a menu bar for the program.
        """

        # make the menubar look like a non-mac style.
        self.menuBar().setNativeMenuBar(False)
        
        # put a menu bar across the top.
        menu_bar = self.menuBar()
        
        # Add the canonical file menu
        file_menu = menu_bar.addMenu("&File")
        
        simulation_menu = menu_bar.addMenu("&Simulation")
        view_menu       = menu_bar.addMenu("&View")
        help_menu       = menu_bar.addMenu("&Help")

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

    def CreateStatusBar(self):
        """
        @brief Create a status bar, fill with information later.
        """
        self.statusBar()
        
    def CreateCentralWidget(self):
        """
        @brief Construct the main application workspace.
        
        Creates a horizontal splitter containing the
        control and visualization panels.
        """
        
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setHandleWidth(8)
        
        # Control panel
        self.controlPanel  = QWidget()
        self.controlLayout = QVBoxLayout(self.controlPanel)
        self.controlPanel.setStyleSheet(
            "background-color: #dddddd;"
            )

        self.controlLayout.addWidget(QLabel("Controls"))
        self.controlLayout.addStretch()

        # Visualization panel
        self.visualPanel  = QWidget()
        self.visualLayout = QVBoxLayout(self.visualPanel)
        self.visualPanel.setStyleSheet(
            "background-color: #eeeeee;"
            )

        #self.visualLayout.addWidget(QLabel("Visualization"))
        self.imageView = pg.ImageView()
        self.visualLayout.addWidget(self.imageView)
        # color map
        cmap = pg.ColorMap(
            pos = [0.0, 1.0],
            color = [
                (0, 0, 255),
                (255, 0, 0)
                ]
            )
        self.imageView.setColorMap(cmap)

        # Assemble the workspace
        self.splitter.addWidget(self.controlPanel)
        self.splitter.addWidget(self.visualPanel)
        
        self.splitter.setSizes([250, 750])
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)

        self.splitter.setChildrenCollapsible(False)
        
        self.setCentralWidget(self.splitter)

    def TestImage(self):
        """
        @brief Display a synthetic 2D lattice.
        """
        data = np.random.choice([-1, 1], size=(100, 100))
        
        self.imageView.setImage(
            data,
            autoLevels=False,
            levels=(-1, 1)
            )

if __name__ == "__main__":
    # Initialize the application and start the event loop.
    app = QApplication(sys.argv)
    window = Explorer()
    window.show()
    sys.exit(app.exec())



