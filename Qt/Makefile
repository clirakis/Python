##################################################################
#
#	Makefile for thing1.so using gcc on Linux. 
#
#
#	Modified	by	Reason
# 	--------	--	------
#	22-Nov-26       CBL     Original
#
# pip install pybind11
######################################################################
# Machine specific stuff
#
#
LIBRARY = Ising2D.so

#
# Compile time resolution.
#
INCLUDE =  
LIBS =

# Rules to make the object files depend on the sources.
SRC     = 
SRCCPP  = Ising2D.cpp bindings.cpp
SRCS    = $(SRC) $(SRCCPP)

HEADERS = Ising2D.hh Array2D.hh

PYTHON := python3
PYBIND := $(shell $(PYTHON) -m pybind11 --includes)
EXT    := $(shell $(PYTHON)-config --extension-suffix)

# Compilier defs.
#
CC  = gcc
CPP = g++
LD  = g++
AR  = ar
ARFLAGS = -r
CFLAGS = -O2 -Wall -DPOSIX -fPIC $(INCLUDE) $(PYBIND)
# LIBPATH defined externally for more stuff if necessary. 
LDFLAGS = -shared -undefined dynamic_lookup

# Rules to make the object files depend on the sources.
SRCS    = $(SRC) $(SRCCPP)

# Rules to make the object files depend on the sources.
OBJSC   = ${SRC:.c=.o}
OBJSCPP = ${SRCCPP:.cpp=.o}
OBJS    = $(OBJSC) $(OBJSCPP)

.cpp.o:
	$(CPP) $(CFLAGS) -c $<
.c.o:
	$(CC) $(CFLAGS) -c $<

$(LIBRARY): $(OBJS) $(HEADERS)
	$(LD) $(LDFLAGS) -o $(LIBRARY) $(OBJS)


$(TARGET): $(OBJS) 
	echo "External Compliation flags were $(EXT_CFLAGS) \n" 
	$(LD) $(OBJS) $(LDFLAGS) -o $(TARGET)


# When we build all, what do we build?
all:      $(LIBRARY)




clean:
	\rm -f *.d
	\rm -f *.o
	\rm -f *.bak
	\rm -f *~
	\rm -f *Dict*
	\rm -f $(TARGET)
	\rm -f $(LIBRARY)

