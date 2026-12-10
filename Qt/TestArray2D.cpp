/*
 * Compile with: 
 * g++ -std=c++17 -Wall -Wextra TestArray2D.cpp -o TestArray2D
 * ./TestArray2D
 */

#include <iostream>
#include <cassert>
#include "Array2D.hh"

int main(void)
{
    Array2D<int32_t> a(10);
    Array2D<double>  b(10, 0.0);

    assert(a.Mean() == 1.0);
    assert(b.Mean() == 0.0);

    a.Set(-1);
    b.Set(0.25);

    assert(a.Mean() == -1.0);
    assert(b.Mean() == 0.25);

    a(2,3) = 1;
    b(2,3) = 0.75;

    assert(a(2,3) == 1);
    assert(b(2,3) == 0.75);

    // Test assignment.
    Array2D<double> c(10);
    c = b;

    assert(c(2,3) == 0.75);
    assert(c.Mean() == b.Mean());

    // Test contiguous memory access.
    assert(b.Data()[23] == 0.75);

    // Verify independent storage.
    c(2,3) = 0.5;
    assert(b(2,3) == 0.75);

    std::cout << "All tests passed." << std::endl;

    return 0;
}
