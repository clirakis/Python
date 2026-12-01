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
    QSlider,
    QGroupBox,
    QFormLayout,
    QDoubleSpinBox,
    QSpinBox,
    QComboBox,
    QPushButton,
    )
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QAction, QActionGroup

# math stuff
import numpy as np
import math
import scipy.constants   as konst
from time import perf_counter
import Ising2D

# Graphing. Love this. 
import pyqtgraph as pg


from PyQt6.QtGui import QAction, QKeySequence

class Explorer(QMainWindow):
    def __init__(self):
        super().__init__()
        # setup initial starting parameters. 
        self.latticeDim = 100

        # By default PyQtGraph orientation is 90 degrees off.
        # This will fix that. 
        pg.setConfigOptions(imageAxisOrder="row-major")
        
        self.setWindowTitle("Physics Explorer")
        self.resize(1000, 700)
        self.CreateMenuBar()
        self.CreateStatusBar()
        self.CreateCentralWidget()
        
        # test data
        self.TestImage()
        # put in the declaration of the simulation
        self.ising = Ising2D.Ising2D(1.0, 2.0, self.latticeDim)

        # setup timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.UpdateImage)
        # Start the timer. 
        self.timer.start(100)  # timeout is in ms
        # Grey the buttons appropriately.
        self.Run_action.setEnabled(False)
        self.Halt_action.setEnabled(True)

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

        # add in q actions for File Menu
        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.StandardKey.New) # Ctrl-N
        new_action.setStatusTip("Create a new file")
        new_action.triggered.connect(lambda: self.label.setText("New File"))

        exit_action = QAction("&E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)

        # QAction items for Simulation menu ------------------------
        self.Run_action      = QAction("&Run", self)
        self.Run_action.setStatusTip("Run simulation")
        self.Run_action.triggered.connect(self.Run)

        self.Halt_action      = QAction("&Halt", self)
        self.Halt_action.setStatusTip("Halt simulation")
        self.Halt_action.triggered.connect(self.Halt)

        self.debugAction = QAction("Internal Debug", self)
        self.debugAction.setCheckable(True)

        self.isingAction = QAction("Ising Model", self)
        self.isingAction.setCheckable(True)

        self.modelGroup = QActionGroup(self)
        self.modelGroup.setExclusive(True)
        self.modelGroup.setEnabled(False)


        self.modelGroup.addAction(self.debugAction)
        self.modelGroup.addAction(self.isingAction)

        self.debugMode = True
        self.debugAction.setChecked(True)
        self.modelGroup.triggered.connect(self.selectModel)

        # add separators to menus --------------------------
        file_menu.addAction(new_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        simulation_menu.addAction(self.Run_action)
        simulation_menu.addAction(self.Halt_action)
        simulation_menu.addSeparator()
        simulation_menu.addAction(self.debugAction)
        simulation_menu.addAction(self.isingAction)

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

        # add any additional widgets.

        # Add a label. 
        self.controlLayout.addWidget(QLabel("Controls"))
        
        # Put the various controls in a labeled Group box
        self.timingGroup = QGroupBox("Simulation timing")
        # Allow the user to disable this group
        self.timingGroup.setCheckable(True)

        # and add it to the control widget.
        self.timingLayout = QVBoxLayout(self.timingGroup)

        # slider 
        self.intervalLabel = QLabel("Interval: 100 ms")
        self.intervalSlider = QSlider(Qt.Orientation.Horizontal)
        self.intervalSlider.setRange(10, 1000)
        self.intervalSlider.setValue(100)

        self.intervalSlider.valueChanged.connect(self.SetInterval)

        self.timingLayout.addWidget(self.intervalLabel)
        self.timingLayout.addWidget(self.intervalSlider)

        self.controlLayout.addWidget(self.timingGroup)        

        #self.controlLayout.addWidget(self.intervalLabel)
        #self.controlLayout.addWidget(self.intervalSlider)


        # Add the physics controls.
        self.CreatePhysicsGroup()
        # connect the callbacks for the physics properties.
        self.temperature.valueChanged.connect(self.SetTemperature)
        self.coupling.valueChanged.connect(self.SetCoupling)
        self.field.valueChanged.connect(self.SetField)

        # Add in lattice controls
        self.CreateInitialConditionsGroup()
    
        # make everything fit. In c code expand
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

    def CreatePhysicsGroup(self):
        """
        @brief Construct the physical parameter controls.
        """
        self.physicsGroup = QGroupBox("Physical parameters")
        layout = QFormLayout(self.physicsGroup)

        # Temperature
        self.temperature = QDoubleSpinBox()
        self.temperature.setRange(0.01, 10.0)
        self.temperature.setDecimals(3)
        self.temperature.setSingleStep(0.01)
        self.temperature.setValue(2.27)
        self.temperature.setKeyboardTracking(False)

        # Coupling constant
        self.coupling = QDoubleSpinBox()
        self.coupling.setRange(-5.0, 5.0)
        self.coupling.setDecimals(3)
        self.coupling.setSingleStep(0.01)
        self.coupling.setValue(1.0)

        # External magnetic field
        self.field = QDoubleSpinBox()
        self.field.setRange(-5.0, 5.0)
        self.field.setDecimals(3)
        self.field.setSingleStep(0.01)
        self.field.setValue(0.0)

        layout.addRow("Temperature (T)", self.temperature)
        layout.addRow("Coupling (J)", self.coupling)
        layout.addRow("External field (h)", self.field)

        self.controlLayout.addWidget(self.physicsGroup)

    def CreateInitialConditionsGroup(self):
        """
        @brief Construct the lattice initialization controls.
        """
        self.initialGroup = QGroupBox("Initial conditions")
        layout = QFormLayout(self.initialGroup)

        # Lattice dimension
        self.latticeSize = QSpinBox()
        self.latticeSize.setRange(10, 1000)
        self.latticeSize.setValue(100)

        # Initial configuration
        self.configuration = QComboBox()
        self.configuration.addItems([
            "Random",
            "Ordered up",
            "Ordered down",
            "Stripe"
            ])

        # Stripe width
        self.stripeWidth = QSpinBox()
        self.stripeWidth.setRange(1, 100)
        self.stripeWidth.setValue(2)
        self.stripeWidth.setEnabled(False)

        # Initialization button
        self.initializeButton = QPushButton("Initialize lattice")
        
        layout.addRow("Lattice dimension", self.latticeSize)
        layout.addRow("Configuration", self.configuration)
        layout.addRow("Stripe width", self.stripeWidth)
        layout.addRow(self.initializeButton)

        # Connect signals
        self.configuration.currentTextChanged.connect(
            self.ConfigurationChanged
            )

        self.latticeSize.valueChanged.connect(
            self.LatticeSizeChanged
            )

        self.initializeButton.clicked.connect(
            self.InitializeLattice
            )

        self.controlLayout.addWidget(self.initialGroup)

    def SetTemperature(self,value):
        print(f"T = {value}")
        
    def SetCoupling(self, value):
        print(f"J = {value}")

    def SetField(self, value):
        print(f"h = {value}")

    def UpdateImage(self):
        """
        @brief Update the synthetic lattice display.
        Timeout Proc - placeholder to search by my old thinking
        Called periodically by the application timer.
        """
        if self.debugMode:
            self.TestImage()
        else:
            self.IsingSimulation()
        
    def Run(self):
        self.timer.start()
        self.statusBar().showMessage("Running")
        self.Run_action.setEnabled(False)
        self.Halt_action.setEnabled(True)
        self.modelGroup.setEnabled(False)

    def Halt(self):
        self.timer.stop()
        self.statusBar().showMessage("Halt")
        self.Run_action.setEnabled(True)
        self.Halt_action.setEnabled(False)
        self.modelGroup.setEnabled(True)

    def SetInterval(self, value):
        """
        @brief Set the simulation update interval.
        @param value Interval in milliseconds.
        """
        self.timer.setInterval(value)
        self.intervalLabel.setText(f"Interval: {value} ms")

    def ConfigurationChanged(self, text):
        """
        @brief Enable configuration-specific controls.
        @param text Selected configuration.
        """
        self.stripeWidth.setEnabled(text == "Stripe")

    def LatticeSizeChanged(self, value):
        """
        @brief Adjust the maximum permissible stripe width.
        @param value Lattice dimension.
        """
        self.stripeWidth.setMaximum(value)

    def InitializeLattice(self):
        """
        @brief Generate the selected initial configuration.
        """
        self.Halt()
        
        n = self.latticeSize.value()
        config = self.configuration.currentText()

        if config == "Random":
            data = np.random.choice([-1, 1], size=(n, n))

        elif config == "Ordered up":
            data = np.ones((n, n), dtype=np.int8)

        elif config == "Ordered down":
            data = -np.ones((n, n), dtype=np.int8)

        elif config == "Stripe":
            data = np.ones((n, n), dtype=np.int8)

            width = self.stripeWidth.value()
            start = (n - width) // 2

            data[:, start:start + width] = -1

        self.imageView.setImage(
            data,
            autoRange=True,
            autoLevels=False,
            levels=(-1, 1)
            )

        self.statusBar().showMessage(
            f"Initialized {n} x {n} lattice: {config}"
            )


    def selectModel(self, action):
        self.debugMode = (action == self.debugAction)

    def IsingSimulation(self):
        """
        insert actual simulation image. 
        """
        lattice = self.ising.get_lattice()
        print(lattice.shape)
        print(lattice.dtype)
        print(np.unique(lattice))
        

    def TestImage(self):
        """
        @brief Display a synthetic 2D lattice.
        """
        data = np.random.choice([-1, 1], size=(100, 100))
        #data = np.random.choice([-1, 1],
        #                        size=(self.latticeDim, self.latticeDim))

        # update the image. 
        self.imageView.setImage(
            data,
            autoRange=False,
            autoLevels=False,
            autoHistogramRange=False
            )
        


if __name__ == "__main__":
    # Initialize the application and start the event loop.
    app = QApplication(sys.argv)
    window = Explorer()
    window.show()
    sys.exit(app.exec())



