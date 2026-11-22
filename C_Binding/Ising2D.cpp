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

// Local Includes.
#include "Ising2D.hh"

/**
 ******************************************************************
 *
 * Function Name : module constructor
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
Ising2D::Ising2D (double Jin, double Tin)
{
  J = Jin;
  T = Tin;
  h = 0.0;
}

/**
 ******************************************************************
 *
 * Function Name : Ising2D destructor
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
Ising2D::~Ising2D ()
{
}


/**
 ******************************************************************
 *
 * Function Name : Ising2D function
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
// void* Ising2D::function(const char *Name)
//{
//}
