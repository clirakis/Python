import Ising2D

ising = Ising2D.Ising2D(1.0, 0.0, 100)

ising.SetAll(-1)
ising.SetH(0.0)
ising.ClearLocalField()

# Create a 20 x 20 region of positive field.
for i in range(40, 60):
    for j in range(40, 60):
        ising.SetLocalField(i, j, 5.0)

ising.EnableLocalField(True)

for k in range(100):
    ising.MetropolisSweep()

print(ising.Magnetization())
print(ising.EnergyPerSpin())
