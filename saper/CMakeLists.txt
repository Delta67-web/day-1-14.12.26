cmake_minimum_required(VERSION 3.15)
project(saper LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# pybind11 подхватывается из pip-пакета: путь к нему передаёт build.py
find_package(pybind11 REQUIRED)

# Игровой модуль для Python
pybind11_add_module(saper_core bindings.cpp saper_core.cpp)

# Консольные тесты ядра на чистом C++ (без сторонних библиотек)
add_executable(saper_tests tests_cpp/test_board.cpp saper_core.cpp)

enable_testing()
add_test(NAME core_tests COMMAND saper_tests)
