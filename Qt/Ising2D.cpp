/********************************************************************
 *
 * Module Name : Ising2D.cpp
 *
 * Author/Date : C.B. Lirakis / 22-Nov-26
 *
 * Description : Generic module
 *
 * Restrictions/Limitations :
 *
 * Change Descriptions :
 *
 * Classification : Unclassified
 *
 * References :
 *
 ********************************************************************/
// System includes.
#include <iostream>
using namespace std;
#include <string>
#include <cmath>
#include <algorithm> // for vector operations. 
#include <numeric>

// Local Includes.
#include "Ising2D.hh"

/**
 ******************************************************************
 *
 * Function Name : Ising2D constructor
 *
 * Description : set internal values, setup the random number generator. 
 *
 * Inputs : 
 *          Jin - unitless spin coupling
 *          Tin - unitless temperature
 *          Nin - size of lattice
 *
 * Returns : 
 *
 * Error Conditions : NONE
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
Ising2D::Ising2D (double Jin, double Tin, uint32_t Nin) : fRng(12345), 
							  fUniform(0.0,1.0),
							  fIndex(0, Nin-1)
{
    fJ = Jin;
    fT = Tin;
    fh = 0.0;
    fN = Nin;
    fLocalFieldEnabled = false;

    /* Allocate the matricies */
    fSpins = new Array2D<int32_t>(fN);
    fSpins_save = new Array2D<int32_t>(fN);
    fLocalField = new Array2D<double>(fN);
    fLocalField->Set(0.0);

    //fRng(12345); /* FIXME with better seed. */

    /* Precalc all indicies, should save some speed. */
    fNext.resize(Nin);
    fPrev.resize(Nin);
    for (size_t i=0;i<Nin;i++)
    {
	fNext[i] = (i + 1) % fN;
	fPrev[i] = (i + fN - 1) % fN; 
    }
}
/**
 ******************************************************************
 *
 * Function Name : Ising2D destructor
 *
 * Description : clean up allocated resources, in this case the
 *               2D arrays. 
 *
 * Inputs : None
 *
 * Returns : None
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
Ising2D::~Ising2D ()
{
    delete fSpins;
    delete fSpins_save;
    delete fLocalField;
}

/**
 ******************************************************************
 *
 * Function Name : Reset
 *
 * Description : Set all the spins in the lattice to a random value {-1,1}
 *
 * Inputs : None
 *
 * Returns : None
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
void Ising2D::Reset(void)
{
    /* Row loop */
    for (size_t i=0;i<fN;i++)
    {
	/* Column loop */
	for (size_t j=0; j<fN; j++)
	{
	    if(fUniform(fRng) >0.5)
	    {
		(*fSpins)(i,j) =  1;
	    }
	    else
	    {
		(*fSpins)(i,j) = -1;
	    }
	}
    }
}

/**
 ******************************************************************
 *
 * Function Name : FlipSpin
 *
 * Description : Flip the spin at lattice location i,j
 *
 * Inputs : i - Row, j - column
 *
 * Returns : None
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
void Ising2D::FlipSpin(size_t i, size_t j)
{
    if ((*fSpins)(i,j)<0)
    {
	(*fSpins)(i,j) = 1;
    }
    else
    {
	(*fSpins)(i,j) = -1;
    }
}


/**
 ******************************************************************
 *
 * Function Name : NeighborhoodSum
 *
 * Description : look in the immediate neighborhood of index (i,j)
 *               and return the sum. 
 *
 * Inputs : i - row, j - column
 *
 * Returns : Sum of the 4 nearest neighbors.
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
int32_t Ising2D::NeighborhoodSum(size_t i,size_t j)
{
    return (
	(*fSpins)(fNext[i],j) +
	(*fSpins)(fPrev[i], j) +
	(*fSpins)(i, fNext[j]) +
	(*fSpins)(i, fPrev[j])
	);
}

/**
 ******************************************************************
 *
 * Function Name : Metropolous sweep
 *
 * Description : Each sweep attempts N^2 spin flips. 
 *               The four nearest neighbors determine the energy change. 
 *               The neighborhood sum can only take 4 values {-4, -2, 0, 2, 4}
 *               therefore the exp can be pre-calculated based on T
 *               and significantly speed up the algorithm. 
 *
 * Inputs : None
 *
 * Returns : None
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
void Ising2D::MetropolisSweep(void)
{
    double dE = 0.0;
    int32_t nSum = 0;
    size_t i = 0;
    size_t j = 0;

    /*
     * Loop N^2 times and randomly choose a lattice site. 
     */
    for (size_t k=0;(k<fN*fN);k++)
    {
	i = fIndex(fRng);
	j = fIndex(fRng);

	nSum = NeighborhoodSum(i,j);
	dE = 2.0 * (*fSpins)(i,j) * (fJ * (double)nSum +  EffectiveField(i,j));
	if ((dE<0.0) || 
	    ((fT>0.0) && (fUniform(fRng) < exp(-dE/fT))))
	{
	    (*fSpins)(i,j) *= -1;
	}
    }
}

/**
 ******************************************************************
 *
 * Function Name : EnergyPerSpin
 *
 * Description : Calculate the overall energy per spin
 *
 * Inputs : None
 *
 * Returns : Energy per spin unitless values
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
double Ising2D::EnergyPerSpin(void)
{
    double E = 0.0;
    int32_t s;
    int32_t neighbors;

    for (size_t i=0;i<fN;i++)
    {
	for (size_t j=0;j<fN;j++)
	{
	    s = (*fSpins)(i,j);
	    neighbors = (*fSpins)(fNext[i],j) + (*fSpins)(i,fNext[j]);
	    E -= fJ * s * (double) neighbors;
	    E -= EffectiveField(i,j)*s;
	    
	}
    }
    return E/((double)(fN*fN));
}

/**
 ******************************************************************
 *
 * Function Name : HalfAndHalf
 *
 * Description : Left half of the lattice to spin 1 and Right Half to -1
 *
 * Inputs : None
 *
 * Returns : None
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
void Ising2D::HalfAndHalf(void)
{
    for(size_t i=0; i<fN; i++)
    {
	for(size_t j=0;j<fN;j++)
	{
	    if(j>(fN/2+1))
	    {
		(*fSpins)(i,j) = -1;
	    }
	    else
	    {
		(*fSpins)(i,j) = 1;
	    }
	}
    }
}

/**
 ******************************************************************
 *
 * Function Name : CenterLine
 *
 * Description : Make a vertical line of spins of width
 *
 * Inputs : width in lattice sites. 
 *
 * Returns : None
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
void Ising2D::CenterLine(size_t width)
{
    size_t start = fN/2 - width/2;

    /* Loop over rows */
    for(size_t i=0; i<fN; i++)
    {
 	/* Loop over columns */
	for(size_t j=start;j<(start+width);j++)
	{
	    (*fSpins)(i,j) = 1;
	}
    }
}

/**
 ******************************************************************
 *
 * Function Name : ColumnMean
 *
 * Description : Return the mean of a column
 *
 * Inputs : col to sum over
 *
 * Returns : mean value of spins in that column
 *
 * Error Conditions : None
 * 
 * Unit Tested on: 29-Nov-26
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
double Ising2D::ColumnMean(size_t col)
{
    double sum = 0.0;
    for(size_t j=0; j<fN; j++)
    {
	sum += (double) (*fSpins)(j,col);
    }
    return sum/((double)fSpins->size());
}

/**
 ******************************************************************
 *
 * Function Name : << operator overload for printing out class members.
 *
 * Description :
 *
 * Inputs :
 *
 * Returns :
 *
 * Error Conditions :
 * 
 * Unit Tested on: 
 *
 * Unit Tested by: CBL
 *
 *
 *******************************************************************
 */
std::ostream& operator<<(std::ostream &os, const Ising2D &in)
{
    os << "Ising model parameters: " << endl
       << "    Scaled temperature: " << in.fT << endl
       << "    Magnetic field: " << in.fh << endl
       << "    Square lattice size: " << in.fN << endl;
    return os;
}

