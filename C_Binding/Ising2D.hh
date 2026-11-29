/**
 ******************************************************************
 *
 * Module Name : Ising2D.hh
 *
 * Author/Date : C.B. Lirakis / 22-Nov-26
 *
 * Description : 
 *
 * Restrictions/Limitations :
 *
 * Change Descriptions :
 *
 * Classification : Unclassified
 *
 * References :
 *
 *
 *******************************************************************
 */
#ifndef __ISING2D_hh_
#define __ISING2D_hh_
#include <stdint.h>
#include <random>
#include "Array2D.hh"

/// Module documentation here. 
class Ising2D {
public:
    const double kCharge    = 1.602176634e-19; /* eV */
    const double kBoltzmann = 1.380649e-23;    /* J/K */

    /// Default Constructor
    Ising2D(double Jin, double Tin, uint32_t Nin);

    inline double GetJ(void) const {return fJ;};
  
    /// Default destructor
    ~Ising2D();

    /**
     * Reset the lattice to a random state. 
     */
    void Reset(void);

    /**
     * Put all spins in the ground state (-1)
     */
    inline void SetAll(int32_t val) {fSpins->Set(val);};

    /**
     * Save state, save the state in an intermediate lattice. 
     */
    inline void SaveState(void) {*fSpins_save = *fSpins;};

    /**
     * Restore state, save the state in an intermediate lattice. 
     */
    inline void RestoreState(void) {*fSpins = *fSpins_save;};

    void MetropolisSweep(void);

    double EnergyPerSpin(void);

    void FlipSpin(size_t i, size_t j);

    inline double Magnetization(void) const {return fSpins->Mean();};

    /*
     * Return a physical temperature in K
     * J is not in joules, assume that the coupling is about 1meV
     */
    inline double Temperature(void) 
	{return fJ * 1.0e-3 * kCharge *fT/ kBoltzmann;};

    inline int32_t Spin(size_t i, size_t j) const {return (*fSpins)(i,j);};

    inline size_t  Size(void) const {return fN;}

    inline const int32_t* Data(void) const {return fSpins->Data();};

    inline void SetH(double val) {fh=val;};
    inline double GetH(void) const {return fh;};
    inline size_t GetN(void) const {return fN;};
    inline double GetT(void) const {return fT;};
    inline void   SetT(double val) {fT = val;};

    void HalfAndHalf(void);
    void CenterLine(size_t width);
    double ColumnMean(size_t col);

    friend std::ostream& operator<<(std::ostream &os, const Ising2D &in);

private:

    int32_t NeighborhoodSum(size_t i,size_t j);

    double   fJ;       // Spin-Spin coupling strength eV
    /**
     *  Reduced Temperature but k_B T/J 
     */
    double   fT;
    double   fh;          // Magnetic field
    uint32_t fN;          // Square lattice side. 
    Array2D  *fSpins;
    Array2D  *fSpins_save;

    /* useful pre-compute */
    std::vector<size_t>   fNext;
    std::vector<size_t>   fPrev;


    /*! Random number generator */
    std::mt19937                           fRng;
    /*! Uniform real distribution from {0:1} */
    std::uniform_real_distribution<double> fUniform;
    /*! Uniform integer distribution from {0:N-1} */
    std::uniform_int_distribution<int>     fIndex;

};
#endif
