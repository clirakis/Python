/*
 * Compile with: 
 * g++ -std=c++17 -Wall -Wextra Regression.cpp Ising2D.o -o Regression
 * ./Regression
 */

#include <iostream>
#include <cassert>
#include "Ising2D.hh"
static void TestInitial(void)
{
    Ising2D ising(1.0, 2.0, 10);
    //ising.EnableLocalField(true);

    std::cout << "PGM Begins, ising allocated." << std::endl;
    // Verify initial conditions.
    assert(!ising.IsLocalFieldEnabled());

    for (size_t i = 0; i < ising.Size(); i++)
    {
	for (size_t j = 0; j < ising.Size(); j++)
	{
	    assert(ising.GetLocalField(i,j) == 0.0);
	}
    }

    std::cout << "Step one complete. " << std::endl;

    // Set a local perturbation.
    ising.SetLocalField(2, 3, 0.5);
    assert(ising.GetLocalField(2,3) == 0.5);
    assert(ising.GetLocalField(3,2) == 0.0);

    std::cout << "TWO" << std::endl;
    // Verify enable and disable.
    ising.EnableLocalField(true);
    assert(ising.IsLocalFieldEnabled());

    std::cout << "Three" << std::endl;
    ising.EnableLocalField(false);
    assert(!ising.IsLocalFieldEnabled());

    std::cout << "Four" << std::endl;
    // Verify that disabling preserves the field.
    assert(ising.GetLocalField(2,3) == 0.5);

    std::cout << "five" << std::endl;
    // Clear the perturbation.
    ising.ClearLocalField();
    assert(ising.GetLocalField(2,3) == 0.0);

    std::cout << "All tests complete."<< std::endl;
}
void TestLocalFieldEnergy(void)
{
    Ising2D ising(1.0, 2.0, 10);

    ising.SetAll(1);
    ising.SetH(0.0);
    ising.ClearLocalField();

    const double eps = 1.0e-12;

    // Original Hamiltonian.
    assert(std::abs(ising.EnergyPerSpin() + 2.0) < eps);

    // Enable local field with zero perturbation.
    ising.EnableLocalField(true);
    assert(std::abs(ising.EnergyPerSpin() + 2.0) < eps);

    // Single site perturbation.
    ising.SetLocalField(2, 3, 0.5);
    assert(std::abs(ising.EnergyPerSpin() + 2.005) < eps);

    // Rectangular perturbation.
    ising.ClearLocalField();

    for (size_t i=2; i<6; i++)
    {
        for (size_t j=2; j<6; j++)
        {
            ising.SetLocalField(i,j,0.5);
        }
    }

    assert(std::abs(ising.EnergyPerSpin() + 2.080) < eps);

    // Disable without clearing.
    ising.EnableLocalField(false);
    assert(std::abs(ising.EnergyPerSpin() + 2.0) < eps);

    // Re-enable and verify field preservation.
    ising.EnableLocalField(true);
    assert(std::abs(ising.EnergyPerSpin() + 2.080) < eps);

    // Verify superposition of global and local fields.
    ising.SetH(0.1);
    assert(std::abs(ising.EnergyPerSpin() + 2.180) < eps);

    // Reverse all spins.
    ising.SetAll(-1);
    assert(std::abs(ising.EnergyPerSpin() + 1.820) < eps);

    std::cout << "Local field energy tests passed."
              << std::endl;
}

void TestLocalFieldDynamics(void)
{
    Ising2D ising(1.0, 0.0, 10);

    ising.SetAll(-1);
    ising.SetH(0.0);
    ising.ClearLocalField();

    // Strong local field, but disabled.
    ising.SetLocalField(5,5,5.0);
    ising.EnableLocalField(false);

    for (size_t k=0; k<100; k++)
        ising.MetropolisSweep();

    assert(ising.Spin(5,5) == -1);
    assert(ising.Magnetization() == -1.0);

    // Enable a field below the flipping threshold.
    ising.SetLocalField(5,5,3.0);
    ising.EnableLocalField(true);

    for (size_t k=0; k<100; k++)
        ising.MetropolisSweep();

    assert(ising.Spin(5,5) == -1);
    assert(ising.Magnetization() == -1.0);

    // Increase field above the threshold.
    ising.SetLocalField(5,5,5.0);

    for (size_t k=0; k<100; k++)
        ising.MetropolisSweep();

    assert(ising.Spin(5,5) == 1);
    assert(std::abs(ising.Magnetization() + 0.98)
           < 1.0e-12);

    // Remove the perturbation and observe relaxation.
    ising.EnableLocalField(false);

    for (size_t k=0; k<100; k++)
        ising.MetropolisSweep();

    assert(ising.Spin(5,5) == -1);
    assert(ising.Magnetization() == -1.0);

    std::cout << "Local field dynamics tests passed."
              << std::endl;
}
int main(int argc, char **argv)
{
    TestInitial();
    TestLocalFieldEnergy();
    TestLocalFieldDynamics();
}
