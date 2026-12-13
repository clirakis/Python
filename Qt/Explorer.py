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
from pathlib import Path

#Qt6 includes
from PyQt6.QtCore import Qt, QSignalBlocker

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
    QStackedWidget,
    QCheckBox,
    QDialog,
    QTextBrowser,
    QDialogButtonBox,
    )
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QAction, QActionGroup, QKeySequence

# Graphing. Love this. 
import pyqtgraph as pg

# Needs some definition
from enum import Enum, auto


# math stuff
import numpy as np
import math
import scipy.constants   as konst
from time import perf_counter

# enable the ability to find other models.
base = Path(__file__).resolve().parent.parent
tmp = str(base/"GameOfLife")
sys.path.insert(0, str(base/"QtGameOfLife"))



#import Game of life
from GameOfLife import GameOfLife
#
# Ising model.
#
import Ising2D

# 07-Dec-26
class Model(Enum):
    ISING = auto()
    LIFE  = auto()

class Explorer(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.activeModel = Model.ISING
        
        # setup initial starting parameters. 
        self.latticeDim = 100
        self.sweep      = 0
        self.lifeGeneration = 0
        
        # put in the declaration of the simulation
        self.ising = Ising2D.Ising2D(1.0, 2.0, self.latticeDim)
        self.ising.Reset()

        # Game of life initialization.
        self.life = GameOfLife(self.latticeDim)
        self.life.randomize(0.3)
                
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

        # setup ROI for Ising model. -------------------------------
        self.localFieldROI = pg.RectROI(
            [10, 10],
            [20, 20],
            pen=pg.mkPen('y', width=2),
            movable=True
            )

        self.imageView.addItem(self.localFieldROI)

        self.localFieldROI.sigRegionChangeFinished.connect(
            self.LocalFieldRegionChanged
            )

        # May want to change this and put it on a menu selection
        self.localFieldROI.hide()

        # Setup the ability to change a local domain using the mouse
        self.imageView.getView().scene().sigMouseClicked.connect(
            self.LatticeClicked
            )

        # FINAL SETUP -----------------------------------------------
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

        model_menu      = menu_bar.addMenu("Model")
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
        
        # QAction items for Model menu ------------------------
        modelGroup = QActionGroup(self)
        modelGroup.setExclusive(True)

        self.modelIsingAction = QAction("Ising Model", self)
        self.modelIsingAction.setCheckable(True)
        self.modelIsingAction.setChecked(True)

        self.modelLifeAction = QAction("Conway's Game of Life", self)
        self.modelLifeAction.setCheckable(True)

        modelGroup.addAction(self.modelIsingAction)
        modelGroup.addAction(self.modelLifeAction)

        model_menu.addAction(self.modelIsingAction)
        model_menu.addAction(self.modelLifeAction)

        modelGroup.triggered.connect(self.selectModel)
        
        # QAction items for Simulation menu ------------------------
        self.Run_action      = QAction("&Run", self)
        self.Run_action.setStatusTip("Run simulation")
        self.Run_action.triggered.connect(self.Run)

        self.Halt_action      = QAction("&Halt", self)
        self.Halt_action.setStatusTip("Halt simulation")
        self.Halt_action.triggered.connect(self.Halt)

        self.debugAction = QAction("Internal Debug", self)
        self.debugAction.setCheckable(True)

        self.isingAction = QAction("Active Model", self)
        self.isingAction.setCheckable(True)

        self.testGroup = QActionGroup(self)
        self.testGroup.setExclusive(True)
        self.testGroup.setEnabled(False)


        self.testGroup.addAction(self.debugAction)
        self.testGroup.addAction(self.isingAction)

        self.debugMode = True
        self.debugAction.setChecked(True)
        self.testGroup.triggered.connect(self.selectTest)

        # add separators to menus --------------------------
        file_menu.addAction(new_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        simulation_menu.addAction(self.Run_action)
        simulation_menu.addAction(self.Halt_action)
        simulation_menu.addSeparator()
        simulation_menu.addAction(self.debugAction)
        simulation_menu.addAction(self.isingAction)

        # help Menu -------------------------------------
        help_action = QAction("Model reference    ", self)
        help_action.setShortcut("F1")
        help_action.triggered.connect(self.ShowHelp)

        help_menu.addAction(help_action)

    def CreateStatusBar(self):
        """
        @brief Create a status bar, fill with information later.
        """
        status   = self.statusBar()
        self.runLabel = QLabel("Running")
        self.runLabel.setMinimumWidth(100)
        self.simLabel = QLabel("Test")
        self.simLabel.setMinimumWidth(100)
        self.sweepLabel = QLabel("Sweep:0")
        self.sweepLabel.setMinimumWidth(100)
        self.magLabel = QLabel("M:0.0000")
        self.magLabel.setMinimumWidth(100)
        self.energyLabel = QLabel("E/N: 0.0000")
        self.energyLabel.setMinimumWidth(100)
        self.roiLabel = QLabel("ROI: Off")
        self.roiLabel.setMinimumWidth(130)

        status.addPermanentWidget(self.runLabel, stretch=0)
        status.addPermanentWidget(self.simLabel, stretch=0)
        status.addPermanentWidget(self.sweepLabel, stretch=0)
        status.addPermanentWidget(self.magLabel, stretch=0)
        status.addPermanentWidget(self.energyLabel, stretch=0)
        status.addPermanentWidget(self.roiLabel, stretch=0)        
        
    def CreateCentralWidget(self):
        """
        @brief Construct the main application workspace.
        
        Creates a horizontal splitter containing the
        control and visualization panels.
        Regression: 06-Dec-26
        """
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(8)
        
        # Control panel
        controlPanel  = QWidget()
        controlLayout = QVBoxLayout(controlPanel)
        controlPanel.setStyleSheet(
            "background-color: #dddddd;"
            )
        """
        ========================================================
        Add any additional widgets. -------------
        Adding a stacked widget that gets activated depending on
        what model I want to run.
        ========================================================
        """

        # this is model independent.
        timingGB         = self.CreateTimingGroup()
        controlLayout.addWidget(timingGB)

        # This is turned on and off when model is selected. 
        self.modelStack = QStackedWidget()

        self.IsingControlsGB = self.CreateIsingControls()
        self.LifeControlsGB  = self.CreateLifeControls()

                
        self.modelStack.addWidget(self.IsingControlsGB)
        self.modelStack.addWidget(self.LifeControlsGB)
        controlLayout.addWidget(self.modelStack)

        self.modelStack.setCurrentWidget(self.IsingControlsGB)
        """
        ========================================================
        ========================================================
        """
        
        # make everything fit. In c code expand
        controlLayout.addStretch()

        # Visualization panel
        visualPanel  = QWidget()
        visualLayout = QVBoxLayout(visualPanel)
        visualPanel.setStyleSheet(
            "background-color: #eeeeee;"
            )

        #visualLayout.addWidget(QLabel("Visualization"))
        self.imageView = pg.ImageView()
        visualLayout.addWidget(self.imageView)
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
        splitter.addWidget(controlPanel)
        splitter.addWidget(visualPanel)
        
        splitter.setSizes([250, 750])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        splitter.setChildrenCollapsible(False)
        
        self.setCentralWidget(splitter)

    def CreateTimingGroup(self):
        """
        simulation timing parameters
        Regression: 06-Dec-26
        """
        # Put the various controls in a labeled Group box
        timingGroup = QGroupBox("Simulation timing")
        # Allow the user to disable this group
        timingGroup.setCheckable(True)

        # and add it to the control widget.
        timingLayout = QVBoxLayout(timingGroup)

        # slider 
        self.intervalLabel = QLabel("Interval: 100 ms")
        intervalSlider = QSlider(Qt.Orientation.Horizontal)
        intervalSlider.setRange(10, 1000)
        intervalSlider.setValue(100)

        intervalSlider.valueChanged.connect(self.SetInterval)

        timingLayout.addWidget(self.intervalLabel)
        timingLayout.addWidget(intervalSlider)


        # Number of simulation steps per displayed frame.
        self.stepsPerFrame = QSpinBox()
        self.stepsPerFrame.setRange(1, 1000)
        self.stepsPerFrame.setValue(1)
        self.stepsPerFrame.setKeyboardTracking(False)
        
        timingLayout.addWidget(QLabel("Steps per frame"))
        timingLayout.addWidget(self.stepsPerFrame)

        return timingGroup
        

    def CreateIsingControls(self):
        """
        Create all the control devices/widgets for the Ising model.
        Regression: 06-Dec-26
        """

        IsingControlsGB = QGroupBox("Ising Parameters")
        controlLayout   = QVBoxLayout(IsingControlsGB)

       
        # Add a label. 
        #controlLayout.addWidget(QLabel("Controls"))
        
        # Add the physics controls.
        PhysicsGB  = self.CreatePhysicsGroup()
        controlLayout.addWidget(PhysicsGB)
 

        # Add in lattice controls
        self.initialGroup = self.CreateInitialConditionsGroup()
        controlLayout.addWidget(self.initialGroup)

        return  IsingControlsGB

    def CreatePhysicsGroup(self):
        """
        @brief Construct the physical parameter controls.
        Regression: 06-Dec-26
        """
        physicsGroup = QGroupBox("Physical parameters")
        #self.physicsGroup.setEnabled(False) 
        layout = QFormLayout(physicsGroup)

        # Temperature
        temperature = QDoubleSpinBox()
        temperature.setRange(0.01, 10.0)
        temperature.setDecimals(3)
        temperature.setSingleStep(0.01)
        temperature.setKeyboardTracking(False)
        temperature.setValue(self.ising.GetT())

        # Coupling constant
        coupling = QDoubleSpinBox()
        coupling.setRange(-5.0, 5.0)
        coupling.setDecimals(3)
        coupling.setSingleStep(0.01)
        coupling.setValue(self.ising.GetJ())
        
        # External magnetic field
        field = QDoubleSpinBox()
        field.setRange(-5.0, 5.0)
        field.setDecimals(3)
        field.setSingleStep(0.01)
        field.setValue(self.ising.GetH())

        # Local perterbation by magnetic field
        self.localFieldEnable = QCheckBox("Enable local field")
        self.localFieldEnable.setChecked(False)

        self.localFieldEnable.toggled.connect(
            self.LocalFieldEnableChanged
            )

        # permit changing the local magnetic field.
        # Local magnetic field strength
        self.localFieldStrength = QDoubleSpinBox()
        self.localFieldStrength.setRange(-5.0, 5.0)
        self.localFieldStrength.setDecimals(3)
        self.localFieldStrength.setSingleStep(0.01)
        self.localFieldStrength.setKeyboardTracking(False)
        self.localFieldStrength.setValue(1.0)
        self.localFieldStrength.setEnabled(False)

        self.localFieldStrength.valueChanged.connect(
            self.LocalFieldRegionChanged
            )

        
        layout.addRow("Temperature (T)", temperature)
        layout.addRow("Coupling (J)", coupling)
        layout.addRow("External field (h)", field)
        layout.addRow(self.localFieldEnable)        
        layout.addRow("Local field (b)", self.localFieldStrength)

        # connect the callbacks for the physics properties.
        temperature.valueChanged.connect(self.SetTemperature)
        coupling.valueChanged.connect(self.SetCoupling)
        field.valueChanged.connect(self.SetField)
        
        return physicsGroup

    def CreateInitialConditionsGroup(self):
        """
        @brief Construct the lattice initialization controls.
        Regression: 06-Dec
        """
        initialGroup = QGroupBox("Initial conditions")
        initialGroup.setEnabled(False)   # don't change when running
        layout = QFormLayout(initialGroup)

        # Lattice dimension
        self.latticeSize = QSpinBox()
        self.latticeSize.setRange(10, 1000)
        self.latticeSize.setValue(self.latticeDim)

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
        initializeButton = QPushButton("Initialize lattice")
        
        layout.addRow("Lattice dimension", self.latticeSize)
        layout.addRow("Configuration", self.configuration)
        layout.addRow("Stripe width", self.stripeWidth)
        layout.addRow(initializeButton)

        # Connect signals
        self.configuration.currentTextChanged.connect(
            self.ConfigurationChanged
            )

        self.latticeSize.valueChanged.connect(
            self.LatticeSizeChanged
            )

        initializeButton.clicked.connect(
            self.InitializeLattice
            )

        return initialGroup

    def SetTemperature(self,value):
        self.ising.SetT(value)
        
    def SetCoupling(self, value):
        self.ising.SetJ(value)
        
    def SetField(self, value):
        self.ising.SetH(value)

    def CreateLifeControls(self):
        """
        @brief Create the Game of Life control panel.
        """

        LifeControlsGB = QGroupBox("Game of Life Parameters")
        controlLayout  = QVBoxLayout(LifeControlsGB)

        self.lifeInitialGroup = self.CreateLifeInitialConditionsGroup()
        controlLayout.addWidget(self.lifeInitialGroup)
        
        return LifeControlsGB

    def LocalFieldEnableChanged(self, enabled):
        """
        @brief Enable or disable the local magnetic field.
        """
        if enabled:
            self.LocalFieldRegionChanged()
            
        self.ising.EnableLocalField(enabled)
        self.localFieldROI.setVisible(enabled)
        self.localFieldStrength.setEnabled(enabled)
        if not enabled:
            self.roiLabel.setText("ROI: Off")

    def LocalFieldRegionChanged(self):
        """
        @brief callback for changing ROI in ISING model.
        This callback is invoked after the local field selection is
        complete. 
        """
        pos  = self.localFieldROI.pos()
        size = self.localFieldROI.size()
        
        n = int(self.latticeSize.value())

        j0 = max(0, int(math.floor(pos.x())))
        i0 = max(0, int(math.floor(pos.y())))

        j1 = min(n, int(math.ceil(pos.x() + size.x())))
        i1 = min(n, int(math.ceil(pos.y() + size.y())))

        # put this into the C model. 
        self.ising.ClearLocalField()

        #b = 1.0  # Temporary local field strength
        b = self.localFieldStrength.value()

        for i in range(i0, i1):
            for j in range(j0, j1):
                self.ising.SetLocalField(i, j, b)

        # DeBUG
        #print(f"Rows:    {i0} to {i1}")
        #print(f"Columns: {j0} to {j1}")
        width  = max(0, j1 - j0)
        height = max(0, i1 - i0)
        self.roiLabel.setText(f"ROI: {width} x {height}")

       
# =======================================================================

    def CreateLifeInitialConditionsGroup(self):
        """
        @brief Construct Game of Life initialization controls.
        """

        initialGroup = QGroupBox("Initial conditions")
        initialGroup.setEnabled(False)
        layout = QFormLayout(initialGroup)

        # Lattice dimension
        self.lifeLatticeSize = QSpinBox()
        self.lifeLatticeSize.setRange(10, 1000)
        self.lifeLatticeSize.setValue(100)

        # Initial configuration
        self.lifeConfiguration = QComboBox()
        self.lifeConfiguration.addItems([
            "Random",
            "Empty",
            "Glider",
            "Blinker",
            "Gosper glider gun"
            ])

        # Initial population density
        self.lifeDensity = QDoubleSpinBox()
        self.lifeDensity.setRange(0.0, 1.0)
        self.lifeDensity.setDecimals(3)
        self.lifeDensity.setSingleStep(0.01)
        self.lifeDensity.setValue(0.3)
        
        initializeButton = QPushButton("Initialize lattice")
        
        layout.addRow("Lattice dimension", self.lifeLatticeSize)
        layout.addRow("Configuration", self.lifeConfiguration)
        layout.addRow("Population density", self.lifeDensity)
        layout.addRow(initializeButton)

        self.lifeConfiguration.currentTextChanged.connect(
            self.LifeConfigurationChanged
            )

        self.lifeLatticeSize.valueChanged.connect(
            self.LifeLatticeSizeChanged
            )

        initializeButton.clicked.connect(
            self.InitializeLifeLattice
            )


        return initialGroup

    def LifeConfigurationChanged(self, text):
        """
        @brief Enable configuration-specific controls.
        """
        self.lifeDensity.setEnabled(text == "Random")

    def LifeLatticeSizeChanged(self, value):
        """
        @brief Adjust the Game of Life lattice
        """
        self.Halt()
        del self.life
        self.life = GameOfLife(value)
        self.InitializeLifeLattice()

    def InitializeLifeLattice(self):
        """
        @brief Generate the selected Life initial configuration.
        """
        self.Halt()

        n = self.life.n
        config = self.lifeConfiguration.currentText()
        c = n // 2

        self.life.clear()

        if config == "Random":
            self.life.randomize(self.lifeDensity.value())

        elif config == "Empty":
            pass

        elif config == "Glider":
            self.life.set_cell(c-1, c)
            self.life.set_cell(c,   c+1)
            self.life.set_cell(c+1, c-1)
            self.life.set_cell(c+1, c)
            self.life.set_cell(c+1, c+1)

        elif config == "Blinker":
            self.life.set_cell(c, c-1)
            self.life.set_cell(c, c)
            self.life.set_cell(c, c+1)
            
        elif config == "Gosper glider gun":

            if n < 36:
                self.statusBar().showMessage(
                    "Glider gun requires lattice dimension >= 36"
                    )
                self.DisplayLife(autoRange=True)
                return

            pattern = [
                (0, 24),
                (1, 22), (1, 24),
                (2, 12), (2, 13), (2, 20), (2, 21),
                (2, 34), (2, 35),
                (3, 11), (3, 15), (3, 20), (3, 21),
                (3, 34), (3, 35),
                (4, 0),  (4, 1),  (4, 10), (4, 16),
                (4, 20), (4, 21),
                (5, 0),  (5, 1),  (5, 10), (5, 14),
                (5, 16), (5, 17), (5, 22), (5, 24),
                (6, 10), (6, 16), (6, 24),
                (7, 11), (7, 15),
                (8, 12), (8, 13)
                ]

            i0 = (n - 9) // 2
            j0 = (n - 36) // 2

            for i, j in pattern:
                self.life.set_cell(i0 + i, j0 + j)

        self.DisplayLife(autoRange=True)

        self.statusBar().showMessage(
            f"Initialized {n} x {n} lattice: {config}"
            )

    def DisplayLife(self, autoRange=False):
        """
        @brief Display the current Game of Life state.
        """
        self.imageView.setImage(
            self.life.lattice,
            autoRange=autoRange,
            autoLevels=False,
            levels=(0, 1)
            )

        self.sweepLabel.setText(
            f"Gen: {self.life.generation}"
            )

        self.magLabel.setText(
            f"Pop: {self.life.population()}"
            )

        self.energyLabel.setText(
            f"Density: {self.life.density():.4f}"
            )


    # ===================== Model independent. ==================
    def UpdateImage(self):
        """
        @brief Update the synthetic lattice display.
        Timeout Proc - placeholder to search by my old thinking
        Called periodically by the application timer.
        """
        if self.debugMode:
            self.TestImage()
        elif self.activeModel == Model.ISING:
            self.IsingSimulation()
        elif self.activeModel == Model.LIFE:
            self.LifeSimulation()

    def Run(self):
        self.timer.start()
        #self.statusBar().showMessage("Running")
        self.runLabel.setText("Runing")
        self.Run_action.setEnabled(False)
        self.Halt_action.setEnabled(True)
        self.testGroup.setEnabled(False)
        self.initialGroup.setEnabled(False)
        self.lifeInitialGroup.setEnabled(False)

    def Halt(self):
        self.timer.stop()
        #self.statusBar().showMessage("Halt")
        self.runLabel.setText("Halt")
        self.Run_action.setEnabled(True)
        self.Halt_action.setEnabled(False)
        self.testGroup.setEnabled(True)
        self.initialGroup.setEnabled(True)
        self.lifeInitialGroup.setEnabled(True)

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
        @brief Adjust the lattice size
        @param value Lattice dimension.
        """
        self.latticeDim = value
        T = self.ising.GetT()
        J = self.ising.GetJ()
        h = self.ising.GetH()

        del self.ising
        
        self.ising = Ising2D.Ising2D(J,T,self.latticeDim)
        self.ising.SetH(h)
        
        self.LocalFieldEnableChanged(
            self.localFieldEnable.isChecked()
            )

        self.InitializeLattice()

    def InitializeLattice(self):
        """
        @brief Generate the selected initial configuration.
        """
        self.Halt()
        self.sweep = 0
        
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

        self.ising.SetLattice(data)
        self.DisplayIsing(autoRange=True)
        self.statusBar().showMessage(
            f"Initialized {n} x {n} lattice: {config}"
            )

    def LatticeClicked(self, event):
        """
        @brief Handle mouse clicks on individual lattice sites.
        """
        if self.timer.isActive():
            return

        if event.button() != Qt.MouseButton.LeftButton:
            return

        if event.isAccepted():
            return

        imageItem = self.imageView.getImageItem()
        
        pos = imageItem.mapFromScene(event.scenePos())

        i = math.floor(pos.y())
        j = math.floor(pos.x())

        # DEBUG
        #print(f"Selected lattice site: ({i}, {j})")
        if self.activeModel == Model.LIFE:
            n = self.life.n

            if 0 <= i < n and 0 <= j < n:
                self.life.lattice[i, j] ^= 1
                self.DisplayLife()
        elif self.activeModel == Model.ISING:
            n = self.latticeSize.value()

            if 0 <= i < n and 0 <= j < n:
                self.ising.FlipSpin(i, j)
                self.DisplayIsing()
        
    def selectTest(self, action):
        """
        Test or actual model.
        """
        self.debugMode = (action == self.debugAction)
        if self.debugMode:
            self.simLabel.setText("Test Pattern")
        elif self.activeModel == Model.ISING:
            self.simLabel.setText("Ising Simulation")
        elif self.activeModel == Model.LIFE:
            self.simLabel.setText("Game of Life")

    def IsingSimulation(self):
        """
        insert actual simulation image. 
        """
        steps = self.stepsPerFrame.value()
        for i in range(steps):
            self.ising.MetropolisSweep()
        self.sweep += steps
        self.DisplayIsing()

    def DisplayIsing(self, autoRange=False):
        """
        @brief Display the current Ising model state.
        """
        lattice = self.ising.get_lattice()
        
        self.imageView.setImage(
            lattice,
            autoRange=autoRange,
            autoLevels=False,
            levels=(-1, 1)
            )
        
        magnetization = self.ising.Magnetization()
        energy = self.ising.EnergyPerSpin()
        
        self.sweepLabel.setText(f"Sweep: {self.sweep}")
        self.magLabel.setText(f"M: {magnetization:.4f}")
        self.energyLabel.setText(f"E/N: {energy:.4f}")

    def LifeSimulation(self):
        """
        Run the Game of Life simulation
        """
        previous = self.life.lattice.copy()
        
        steps = self.stepsPerFrame.value()
        for i in range(steps):
            self.life.step()
        self.DisplayLife()

        if np.array_equal(previous, self.life.lattice):
            self.Halt()
            self.statusBar().showMessage("Conway Static configuration reached")

    def selectModel(self, action):
        """
        From the simulation menu, select which thing
        we want to explore. 
        """
        
        self.Halt()
        
        if action == self.modelIsingAction:
            self.activeModel = Model.ISING
            self.modelStack.setCurrentWidget(self.IsingControlsGB)
            self.DisplayIsing(autoRange=True)

        elif action == self.modelLifeAction:
            self.activeModel = Model.LIFE
            self.modelStack.setCurrentWidget(self.LifeControlsGB)
            self.DisplayLife(autoRange=True)
            
        self.localFieldROI.setVisible(
            self.activeModel == Model.ISING
            and self.localFieldEnable.isChecked()
            )
        self.selectTest(self.testGroup.checkedAction())
        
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
        
    def ShowHelp(self):
        """
        @brief Display the model reference documentation.
        """
        dialog = QDialog(self)
        dialog.setWindowTitle("Physics Explorer - Reference")
        dialog.resize(650, 500)

        layout = QVBoxLayout(dialog)
        
        browser = QTextBrowser()
        browser.setHtml(self.IsingHelpText())
        layout.addWidget(browser)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
            )
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        dialog.exec()

    def IsingHelpText(self):
        """
        @brief Reference material for the Ising model.
        """
        return """
        <h1>Two-dimensional Ising Model</h1>

        <p>A square lattice of interacting spins,
        each having a value of +1 or -1.</p>

        <h2>Units and conventions</h2>

        <p>Boltzmann's constant is set to unity
        (k<sub>B</sub> = 1). Temperature and magnetic
        field parameters are expressed in energy units.</p>

        <table cellpadding="5" cellspacing="0" border="1">
        <tr><th>Parameter</th><th>Description</th></tr>
        <tr><td>J</td><td>Nearest-neighbor coupling energy</td></tr>
        <tr><td>T</td><td>Temperature in energy units</td></tr>
        <tr><td>h</td><td>Global magnetic field energy</td></tr>
        <tr><td>b</td><td>Local magnetic field energy</td></tr>
        <tr><td>N</td><td>Total number of lattice sites</td></tr>
        <tr><td>M</td><td>Mean magnetization per spin</td></tr>
        <tr><td>E/N</td><td>Energy per spin</td></tr>
        </table>

        <h2>Critical temperature</h2>

        <p>For the infinite square lattice with positive J
        and zero applied field:</p>

        <p>T<sub>c</sub> = 2J / ln(1 + sqrt(2))
        &asymp; 2.269185 J</p>

        <h2>Simulation time</h2>

        <p>One Monte Carlo sweep consists of N attempted
        spin updates. Sweeps are algorithmic time units,
        not physical seconds.</p>

        <h2>Local magnetic field</h2>

        <p>The rectangular region of interest (ROI)
        defines the lattice sites subjected to an
        additional magnetic field b.</p>

        <p>The effective applied field inside the ROI
        is h + b. Outside the ROI it is h.</p>
        """

if __name__ == "__main__":
    # Initialize the application and start the event loop.
    app = QApplication(sys.argv)
    window = Explorer()
    window.show()
    sys.exit(app.exec())



