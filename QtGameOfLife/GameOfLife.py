"""
 ####################################################################
  GameOfLife.py

  Instantiation of Conway's game of life. 

  Modified   By   Reason
  --------   --   ------
  03-Dec-26  CBL  Original

  References:
  
  Notes:
  ####################################################################
"""
# My imports
import numpy as np


class GameOfLife:
    """Two-dimensional Conway's Game of Life."""

    def __init__(self, n=100):
        self.n = n
        self.lattice = np.zeros((n, n), dtype=np.int8)
        self.generation = 0

    def randomize(self, p=0.5):
        """Initialize with probability p of a living cell."""
        self.lattice = (
            np.random.random((self.n, self.n)) < p
        ).astype(np.int8)
        self.generation = 0

    def clear(self):
        """Clear the lattice."""
        self.lattice.fill(0)
        self.generation = 0

    def set_cell(self, i, j, value=1):
        """Set an individual cell."""
        self.lattice[i, j] = value

    def neighbors(self):
        """Count living neighbors with periodic boundaries."""
        count = np.zeros_like(self.lattice)

        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if i == 0 and j == 0:
                    continue

                count += np.roll(
                    self.lattice, (i, j), axis=(0, 1)
                )

        return count

    def step(self):
        """Advance the lattice by one generation."""
        count = self.neighbors()

        survive = (self.lattice == 1) & (count == 2)
        birth = (count == 3)

        self.lattice = (survive | birth).astype(np.int8)
        self.generation += 1

    def population(self):
        """Return the number of living cells."""
        return np.sum(self.lattice)

    def density(self):
        """Return the fraction of living cells."""
        return np.mean(self.lattice)

