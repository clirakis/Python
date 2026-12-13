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

/**
 *@class Ising2D
 *@brief class encapsulating the inner workings of the 2D Ising model. 
 */
class Ising2D {
public:
    /**
     * Physics constants. 
     */
    const double kCharge    = 1.602176634e-19; /* eV */
    const double kBoltzmann = 1.380649e-23;    /* J/K */
    // Temperature expressed in energy units.
    // Boltzmann constant k_B is set to unity.
    const double k_B        = 1.0;  /* For the model's sake. */

    /**
     * @brief constructor for 2D Ising class. 
     * @param Jin - unitless spin-spin interaction strength. 
     * @prarm Tin - uintless Temperature
     * @param Nin - Size of matrix to declare. 
     */
    Ising2D(double Jin, double Tin, uint32_t Nin);

    /**
     *@brief Access to internal spin-spin coupling constant. 
     */
    inline double GetJ(void) const {return fJ;};
    inline void SetJ(double val) {fJ = val;};
  
    /// Default destructor
    ~Ising2D();

    /**
     * @brief Reset the lattice spins to a random state. 
     */
    void Reset(void);

    /**
     * @brief Put all spins in the either 1 or -1 spin state. 
     * Global set
     * @param val - 1 or -1
     */
    inline void SetAll(int32_t val) {fSpins->Set(val);};

    inline void SetLattice(const int32_t *data)
	{
	    std::copy_n(data, fN*fN, fSpins->Data());
	}

    /**
     * @brief Save state, save the state in an intermediate lattice. 
     */
    inline void SaveState(void) {*fSpins_save = *fSpins;};

    /**
     * @brief Restore state, save the state in an intermediate lattice. 
     */
    inline void RestoreState(void) {*fSpins = *fSpins_save;};

    /**
     * @brief - do the actual Metropolis sweep (monte carlo) for 
     *          the spin spin interaction based on the temperature, 
     *          spin-spin strength and the applied magnetic field. 
     */
    void MetropolisSweep(void);

    /**
     * @brief Calculate the total energy per spin .
     * @return Energy in unitless values. 
     */
    double EnergyPerSpin(void);

    /**
     * @brief Flip the spin at lattice location i,j
     */
    inline void FlipSpin(size_t i, size_t j) {(*fSpins)(i,j) *= -1;};

    /**
     * @brief calculate the overall Magnetization of the bulk.
     * @return Magnetization in arbitray units.  
     */
    inline double Magnetization(void) const {return fSpins->Mean();};

    /*
     * @brief Return a physical temperature in K
     * J is not in joules, assume that the coupling is about 1meV
     */
    inline double Temperature(void) 
	{return fJ * 1.0e-3 * kCharge *fT/ kBoltzmann;};

    /**
     * @brief return the spin value {-1,1} at lattice location i,j
     * @param i - Row
     * @param j - column
     * @return - spin {-1,1} at (i,j)
     */
    inline int32_t Spin(size_t i, size_t j) const {return (*fSpins)(i,j);};

    /**
     * @brief return the overall size (one dimension) of the lattice. 
     */
    inline size_t  Size(void) const {return fN;}

    /**
     * @brief get an int32_t pointer to the spin data. 
     */
    inline const int32_t* Data(void) const {return fSpins->Data();};

    /**
     * @brief set the global magnetic field value. 
     */
    inline void SetH(double val) {fh=val;};
    /**
     * @brief access the global magnetic field value
     */
    inline double GetH(void) const {return fh;};
    /**
     * @brief Access the size of the lattice. 
     */
    inline size_t GetN(void) const {return fN;};
    /**
     * @brief Access the unitless temperature. 
     */
    inline double GetT(void) const {return fT;};
    /**
     * @brief Set the unitless temperature {1.0-2.65}
     */
    inline void   SetT(double val) {fT = val;};

    /**
     * @brief Set the lattice to half spin up RIGHT and half spin down LEFT
     */
    void HalfAndHalf(void);

    /**
     * @brief Make a line of spin up down the center +/- Width/2
     */
    void CenterLine(size_t width);

    /**
     * @brief Calculate the mean of a column
     * @param col - column of desired mean
     * @return mean sum in column/N
     */
    double ColumnMean(size_t col);

    /**
     * Turn local field perturbations on and off. 
     */
    inline void EnableLocalField(bool enable)
	{
	    fLocalFieldEnabled = enable;
	}

    inline bool IsLocalFieldEnabled() const
	{
	    return fLocalFieldEnabled;
	}
    /**
     * @brief Set the local magnetic field at lattice site i,j.
     */
    inline void SetLocalField(size_t i, size_t j, double val)
	{
	    (*fLocalField)(i,j) = val;
	}

    /**
     * @brief Return the local magnetic field at lattice site i,j.
     */
    inline double GetLocalField(size_t i, size_t j) const
	{
	    return (*fLocalField)(i,j);
	}

    /**
     * @brief Clear all local magnetic field perturbations.
     */
    inline void ClearLocalField(void)
	{
	    fLocalField->Set(0.0);
	}


    /**
     * @brief print out class elements (not the lattice.)
     */
    friend std::ostream& operator<<(std::ostream &os, const Ising2D &in);

private:

    int32_t NeighborhoodSum(size_t i,size_t j);

    double   fJ;            /**< Spin-Spin coupling strength eV */
    bool     fLocalFieldEnabled; /**< Turn local field on and off. */
    /**
     *  Reduced Temperature but k_B T/J 
     */
    double   fT;
    double   fh;                    /**< Magnetic field       */
    uint32_t fN;                    /**< Square lattice side  */
    Array2D<int32_t>  *fSpins;      /**< Stored spins         */
    Array2D<int32_t>  *fSpins_save; /**< local copy of stored spins. */
    Array2D<double>   *fLocalField; /**< introduction of a local field. */

    /* useful pre-compute */
    std::vector<size_t>   fNext;  /**< pre-defined pointers for neighborhood */
    std::vector<size_t>   fPrev;  /**< pre-defined pointers for neighborhood */

    /*! Random number generator */
    std::mt19937                           fRng;
    /*! Uniform real distribution from {0:1} */
    std::uniform_real_distribution<double> fUniform;
    /*! Uniform integer distribution from {0:N-1} */
    std::uniform_int_distribution<int>     fIndex;


   /**
    * @brief Calculate the effective magnetic field at site i,j.
    */
    inline double EffectiveField(size_t i, size_t j) const
	{
	    return fh + (fLocalFieldEnabled ?
			 (*fLocalField)(i,j) : 0.0);
	}
};
#endif
