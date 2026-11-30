"""
 ####################################################################
  Ising.py

  2D Ising model

  Modified   By   Reason
  --------   --   ------
  28-Nov-26  CBL  Original, using the C++ bindings see if this
                  gives the same results. 

  References:
  
  Notes:
  ####################################################################
"""
# My imports
import numpy as np
import matplotlib.pyplot as plt
import math
import scipy.constants   as konst
from time import perf_counter
import Ising2D

class I2D:
    def __init__(self):
        """
        Initialize the model. 
        """
        self.model = Ising2D.Ising2D(1, 1.5, 64)
        self.model.Reset()


    def PlotInitial(self):
        plt.figure(figsize=(6,6))
        spins = self.model.get_lattice()
        plt.imshow(spins, cmap="coolwarm", vmin=-1, vmax=1,
                   interpolation="nearest")
        plt.title("Initial random configuration")
        plt.show()

    def PlotColumnMagnetization(self):
        """
        Get mean on a column by column basis
        """
        N = self.model.GetN();
        column_m = np.zeros(N)
        for i in range(N):
            column_m[i] = self.model.ColumnMean(i)
        plt.figure(figsize=(8,4))
        plt.plot(column_m, marker='.')
        plt.axhline(0, color='black', linestyle='--')
        plt.xlabel('Column')
        plt.ylabel('Average spin')
        plt.title('Column Magnetization')
        plt.grid()
        plt.show()

    def InterfacePosition(self):
        positions=[]

        spins = self.model.get_lattice()
        for row in spins:
            # find +1 to -1 transisitions
            crossings = np.where(
                (row[:-1] == 1) & (row[1:] == -1)
                )[0]
            if len(crossings)>0:
                # Select crossing nearest to the center
                x = crossings[np.argmin(
                    np.abs(crossings - self.model.GetN()//2)
                    )]
                positions.append(x+0.5)
            else:
                positions.append(np.nan)
                
        return np.array(positions)

        
    def CurrentState(self):
        """
        Print out the Magnetization and current energy per spin a
        this time step. 
        """
        energy = self.model.EnergyPerSpin()
        mag    = self.model.Magnetization()
        print(f"Magnetization: {mag:.4f}")
        print(f"Energy per spin: {energy:.4f}")

    def SimpleLoop(self):
        # Now evolve the system 
        # Observe after 0, 10 50 200 1000 iterations

        checkpoints = [0, 10, 50, 200, 1000]
        #checkpoints = [0, 100, 500, 2000, 10000]

        fig, axes = plt.subplots(1, len(checkpoints),figsize=(16,4))

        completed = 0
        t0 = perf_counter()
        for ax, target in zip(axes, checkpoints):
            for _ in range(target-completed):
                self.model.MetropolisSweep()
            completed = target
            spins = self.model.get_lattice()

            ax.imshow( spins, cmap="coolwarm", vmin=-1, vmax=1, interpolation="nearest")
            ax.set_title(f"{target} sweeps")
            ax.axis("off")

            # per checkpoint
            self.CurrentState()
        dt = perf_counter() - t0
        print(f"Elapsed time: {dt:.6f} seconds")
        plt.tight_layout()
        plt.suptitle(str(self))
        plt.show()

        
    def __str__(self):
        """
        Show the current conditions for the model.
        """
        return (f"Side: {self.model.GetN()}, Spin coupling: {self.model.GetJ()}, Temperature: {self.model.GetT()}, Magnetic Field: {self.model.GetH()}")

    
    
def TemperatureLoop():
    print('Temperature Loop.')
    i2d = I2D()
    #i2d.PlotInitial()
    #i2d.SimpleLoop()
    i2d.model.SaveState()

    # Temperature Loop
    temperatures = [1.5, 1.7, 1.9, 2.1, 2.3, 2.5, 3.0]
    for T in temperatures:
        i2d.model.SetT(T)
        i2d.model.RestoreState()
        i2d.SimpleLoop()

def DividedEvolution():
    print('Divided Evolution')
    i2d = I2D()
    print('Half', i2d)
    i2d.model.HalfAndHalf()
    print('plot')
    i2d.SimpleLoop()
    i2d.PlotColumnMagnetization()
    #
    positions = i2d.InterfacePosition()
    spins = i2d.model.get_lattice()
    plt.imshow(spins, cmap='coolwarm', vmin=-1, vmax=1, interpolation='nearest')
    plt.plot(positions, np.arange(i2d.model.GetN()), 'k-')
    plt.xlabel('Interface position')
    plt.ylabel('Row')
    plt.title('Ising domain boundry')
    plt.grid(True)
    plt.show()

def LocalPerterbation():
    print('Local perterbation')
    i2d = I2D()
    print('Ground state', i2d)
    i2d.model.SetAll(-1)
    i2d.model.CenterLine(8)
    # Flip a spin
    #i2d.FlipSpin(i2d.N//2, i2d.N//2+3)
    #i2d.FlipSpin(i2d.N//2, i2d.N//2-3)
    i2d.model.SetH(0.075)
    print('plot')
    #i2d.PlotInitial()
    i2d.SimpleLoop()
    
def Simple():
    i2d = I2D()
    i2d.SimpleLoop()
    
def Tests():
    i2d = I2D()
    # Test copy and restore
    i2d.PlotInitial()
    i2d.model.SaveState()
    print(type(i2d))
    print([x for x in dir(i2d) if "Set" in x])
    i2d.model.SetAll(-1)
    i2d.PlotInitial()
    i2d.model.RestoreState()
    i2d.PlotInitial()
    
    #i2d.SimpleLoop()
    
if __name__ == '__main__':
    #Simple()
    #Tests()
    #TemperatureLoop()
    #DividedEvolution()
    LocalPerterbation()
