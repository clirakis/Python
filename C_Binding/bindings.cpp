#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <cstring>
#include <stdint.h>
#include "Ising2D.hh"
namespace py = pybind11;

PYBIND11_MODULE(Ising2D, m) {
    py::class_<Ising2D>(m, "Ising2D")
	.def(py::init<double, double, uint32_t>())
	.def("GetJ", &Ising2D::GetJ)
	.def("Reset", &Ising2D::Reset)
        .def("SetAll<uint8_t>", &Ising2D::SetAll)
	.def("SaveState", &Ising2D::SaveState)
	.def("RestoreState", &Ising2D::RestoreState)
	.def("MetropolousSweep", &Ising2D::MetropolisSweep)
	.def("Temperature", &Ising2D::Temperature)
	.def("Spin<uint8_t, uint8_t>", &Ising2D::Spin)
	.def("get_lattice", [](const Ising2D &self)
	     {
		 int n = self.Size();

		 py::array_t<int> result({n, n});
		 
		 std::memcpy(result.mutable_data(),
			     self.Data(),
			     n * n * sizeof(int));

		 return result;
	     });
}
