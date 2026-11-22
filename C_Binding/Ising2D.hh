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
/// Module documentation here. 
class Ising2D {
public:
    /// Default Constructor
    Ising2D(double J, double T);

  inline double GetJ(void) const {return J;};
  
    /// Default destructor
    ~Ising2D();
    /// Thing1 function
    //void* function(const char *Name);
private:
    double J, T, h;
};
#endif
