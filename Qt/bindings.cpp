#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <pybind11/iostream.h>
#include <cstring>
#include <stdint.h>
#include "Ising2D.hh"
namespace py = pybind11;

PYBIND11_MODULE(Ising2D, m) {
    py::scoped_ostream_redirect redirect(
	std::cout,
	py::module_::import("sys").attr("stdout")
	);
    py::class_<Ising2D>(m, "Ising2D")
	.def(py::init<double, double, uint32_t>())
	.def("GetJ", &Ising2D::GetJ)
	.def("GetN", &Ising2D::GetN)
	.def("GetT", &Ising2D::GetT)
	.def("SetT", &Ising2D::SetT)
	.def("SetH",&Ising2D::SetH)
	.def("GetH", &Ising2D::GetH)
	.def("EnergyPerSpin", &Ising2D::EnergyPerSpin)
	.def("Reset", &Ising2D::Reset)
	.def("HalfAndHalf", &Ising2D::HalfAndHalf)
	.def("CenterLine", &Ising2D::CenterLine)
	.def("ColumnMean", &Ising2D::ColumnMean)
        .def("SetAll", &Ising2D::SetAll, py::arg("val") = -1)
	.def("SaveState", &Ising2D::SaveState)
	.def("RestoreState", &Ising2D::RestoreState)
	.def("MetropolisSweep", &Ising2D::MetropolisSweep)
	.def("Magnetization", &Ising2D::Magnetization)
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
