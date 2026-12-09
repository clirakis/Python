/**
 ******************************************************************
 *
 * Module Name : Array2D.h
 *
 * Author/Date : C.B. Lirakis / 25-Nov-26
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
/**
 * @file  Array2D.hh
 * @brief expands on the vector template to access as 2D array. 
 * @author C.B. Lirakis
 * @date   29-Nov-26
 *
 * To be used in conjuction with the 2D ising model. 
 */
#ifndef __ARRAY2D_hh_
#define __ARRAY2D_hh_
#include <vector> 
#include <algorithm>
#include <stdint.h>
#include <cstddef>
#include <numeric> 


/**
 * @class Array2D 
 * @brief Class encapsulating the construction and management of a 2D array
 * @param T - underlying data type
 * 
 * Expands on std template vector. This is used with the Ising model
 * and the 2D array or grid is NxN in size. It is also only int32_t. 
 */
template <typename T> 
class Array2D {
public:
    /**
     * @brief constructor for Array2D. 
     * @param n - size of square 2D array. 
     *
     * initializes:
     *   fN    - the dimension of the square
     *   fData - the vector of n^2 size
     */
    explicit Array2D(std::size_t n, T value = T{1}) : fN(n), fData(n * n, value) { }


    /**
     * @brief Allows bracketed readable access in a 2D way to 
     *        the vector array. 
     * @return int32_t element at location (i,j)
     */
    inline T& operator()(std::size_t i, std::size_t j)
    {
        return fData[i * fN + j];
    }

    inline const T&& operator()(std::size_t i, std::size_t j) const
    {
        return fData[i * fN + j];
    }
    /**
     * @brief helper function to allow user to know the size of the array. 
     * @return size - fN
     */
    inline size_t size(void) const {return fN;};

    /**
     * @brief Global set the entire matrix to a value. 
     * @param value - int32_t value to preset the matrix to. 
     */
    inline void Set(T value) 
	{
	    std::fill(fData.begin(), fData.end(), value);
	}

    /**
     * @brief Access to the full array for python usage. 
     * @return int32_t pointer to Data. 
     * read only
     */
    inline const T* Data(void) const {return fData.data();};

    /**
     * @brief Access to the full array for python usage. 
     * @return int32_t pointer to Data. 
     * read/write
     */
    inline T* Data(void) {return fData.data();};

    /**
     * @brief calculate the mean of the entire array. 
     * @return sum of elements/number of elements
     */
    inline double Mean(void) const {
	double sum = std::accumulate(fData.begin(), fData.end(), 0.0);
	return sum / fData.size();
    };

    /**
     * @brief equate 2 Array2D objects. 
     */
    Array2D& operator=(const Array2D& rhs) = default;

private:
    /**
     * Size of 2D matrix.
     */
    size_t                fN;
    /**
     * int32_t vector of the data. 
     */
    std::vector <T> fData;

};
#endif
