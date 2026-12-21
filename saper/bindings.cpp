// "Мост" между C++ и Python через pybind11.
// После сборки файл saper_core.pyd (Windows) или saper_core.so (Linux)
// импортируется в Python как обычный модуль:  import saper_core

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "saper_core.h"

namespace py = pybind11;

PYBIND11_MODULE(saper_core, m) {
    m.doc() = "Yadro Sapera na C++ (s prolongami cherez pybind11)";

    py::class_<Board>(m, "Board")
        .def(py::init<int, int, int>(),
             py::arg("width"), py::arg("height"), py::arg("mines"))
        .def("generate", &Board::generate,
             py::arg("seed"), py::arg("safe_x"), py::arg("safe_y"),
             "Rassatavit miny; kletka (safe_x, safe_y) garantirovanno bez miny")
        .def("open", &Board::open,
             py::arg("x"), py::arg("y"),
             "0 - otkryto, 1 - mina (proigrysh), -1 - nekorrectnyy khod")
        .def("toggle_flag", &Board::toggle_flag,
             py::arg("x"), py::arg("y"))
        .def("adjacent", &Board::adjacent,
             py::arg("x"), py::arg("y"))
        .def("set_mine", &Board::set_mine,
             py::arg("x"), py::arg("y"))
        .def("is_won", &Board::is_won)
        .def("is_lost", &Board::is_lost)
        .def("is_generated", &Board::is_generated)
        .def("width", &Board::width)
        .def("height", &Board::height)
        .def("mines", &Board::mines)
        .def("flags", &Board::flags)
        .def("cell", &Board::cell,
             py::arg("x"), py::arg("y"),
             "(mina, otkryta, flag, sosedey) dlya dannoy kletki")
        .def("last_opened", &Board::last_opened)
        .def("all_mines", &Board::all_mines);
}
