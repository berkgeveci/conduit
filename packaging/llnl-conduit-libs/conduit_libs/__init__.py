"""Conduit's C++ libraries, headers and CMake package.

This package is a relocatable Conduit install prefix. The ``conduit`` Python
package (the llnl-conduit wheel) links its libraries, and C++ projects build
against it:

    cmake -DConduit_DIR=$(python -m conduit_libs --cmake-dir) ...
"""
import os

_root = os.path.dirname(os.path.abspath(__file__))


def root_dir():
    """The install prefix (lib/, include/, lib/cmake/conduit)."""
    return _root


def lib_dir():
    return os.path.join(_root, "lib")


def include_dir():
    return os.path.join(_root, "include")


def cmake_dir():
    """The directory holding ConduitConfig.cmake (use as Conduit_DIR)."""
    return os.path.join(_root, "lib", "cmake", "conduit")
