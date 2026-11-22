#include <pybind11/pybind11.h>
#include "Ising2D.hh"
namespace py = pybind11;

PYBIND11_MODULE(Ising2D, m) {
  py::class_<Ising2D>(m, "Ising2D")
    .def(py::init<double, double>())
    .def("GetJ", &Ising2D::GetJ);
}
