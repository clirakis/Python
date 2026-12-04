"""
 ####################################################################
  Dynamics.py

  Visual exploration of conways game of life. 

  Modified   By   Reason
  --------   --   ------
  03-Dec-26  CBL  Original

  References:
  
  Notes:
  ####################################################################
"""
# my imports
import numpy as np
import matplotlib.pyplot as plt
from GameOfLife import GameOfLife

def Test1():
    life = GameOfLife(200)
    life.randomize(0.3)

    fig, axes = plt.subplots(2, 3, figsize=(12, 8))
    
    for ax, target in zip(axes.flat, [0, 10, 50, 100, 500, 1000]):
        
        while life.generation < target:
            life.step()

        ax.imshow(life.lattice, cmap="binary", vmin=0, vmax=1)
        ax.set_title(f"Generation {life.generation}")
        ax.axis("off")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # Initialize the application and start the event loop.
    Test1()

