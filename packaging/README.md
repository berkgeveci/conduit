# Conduit wheels (prototype)

Two wheels, import name `conduit`:

| wheel | in site-packages | what |
|---|---|---|
| `llnl-conduit-libs` | `conduit_libs/` | `libconduit`, `libconduit_relay`, `libconduit_blueprint`, headers and the CMake package: a relocatable install prefix. One `py3-none` wheel per platform. |
| `llnl-conduit` | `conduit/` | the Python package, built with the stable ABI (one `cp311-abi3` wheel per platform, Python 3.11 and later). Requires `llnl-conduit-libs` of the same version and links its libraries. |

(`conduit` on PyPI is an unrelated project, hence the `llnl-` names.)

C++ projects build against the libraries:

```bash
pip install llnl-conduit-libs
cmake -DConduit_DIR=$(python -m conduit_libs --cmake-dir) ...
```

and Python extension wheels that use Conduit's C++ API depend on
`llnl-conduit-libs` and link its libraries through an RPATH to
`<site-packages>/conduit_libs/lib`, as `llnl-conduit` does. `conduit_python.hpp`
(Conduit's Python C API, for extensions that exchange `conduit.Node` objects)
is in the `conduit` package directory.

What is in them: Conduit, Relay (JSON, YAML, Conduit binary; the web server)
and Blueprint. No I/O libraries (HDF5, Silo, ADIOS2) and no MPI for now.

## Building

The wheels are built with [scikit-build-core](https://scikit-build-core.readthedocs.io)
and the `ENABLE_RELOCATABLE_INSTALL` option, which gives the installed
libraries and modules loader-relative RPATHs:

```bash
pip wheel --no-deps packaging/llnl-conduit-libs -w dist
pip wheel --no-deps packaging/llnl-conduit -w dist
```

Release wheels come from [cibuildwheel](https://cibuildwheel.pypa.io) in
`.github/workflows/wheels.yml` (Linux `manylinux_2_28` x86_64 and aarch64,
macOS arm64): `llnl-conduit-libs` first, then `llnl-conduit`, whose tests
install the libraries wheel just built. On Linux, `auditwheel` repairs
`llnl-conduit` with Conduit's libraries excluded; on macOS, `delocate` does.

## Tests

* `tests/check_libs.py`: the libraries wheel's layout.
* `tests/test_conduit.py`: the Python package, its modules linking the
  libraries wheel; a Blueprint mesh through Relay.
* `tests/consumer/`: a C++ program built against the libraries wheel.
