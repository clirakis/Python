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
#ifndef __ARRAY2D_hh_
#define __ARRAY2D_hh_
#include <vector> 
#include <algorithm>
#include <stdint.h>
#include <cstddef>


/// Array2D documentation here. 
class Array2D {
public:
    explicit Array2D(std::size_t n) : fN(n), fData(n * n, 1) { }

    inline int32_t& operator()(std::size_t i, std::size_t j)
    {
        return fData[i * fN + j];
    }

    inline const int32_t& operator()(std::size_t i, std::size_t j) const
    {
        return fData[i * fN + j];
    }

    inline size_t size(void) const {return fN;};

    inline void Set(int32_t value) 
	{
	    std::fill(fData.begin(), fData.end(), value);
	}

    inline const int32_t* Data(void) const {return fData.data();};

    inline double Mean(void) const {
	double sum = std::accumulate(fData.begin(), fData.end(), 0.0);
	return sum / fData.size();
    };

//     Array2D& operator=(const Array2D& rhs)
// 	{
// 	    if (this != &rhs)
// 	    {
// 		fN = rhs.fN;
// 		fData = rhs.fData;
// 	    }
// 	    return *this;
// 	}
    Array2D& operator=(const Array2D& rhs) = default;

private:
    /**
     * Size of 2D matrix.
     */
    size_t               fN;
    std::vector <int32_t> fData;

};
#endif
