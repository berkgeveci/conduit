"""Checks of an installed llnl-conduit-libs wheel."""
import os
import sys

import conduit_libs

root = conduit_libs.root_dir()
for what, path in (("CMake package", os.path.join(conduit_libs.cmake_dir(), "ConduitConfig.cmake")),
                   ("header", os.path.join(conduit_libs.include_dir(), "conduit", "conduit.hpp"))):
    if not os.path.isfile(path):
        sys.exit(f"missing {what}: {path}")
libs = sorted(os.listdir(conduit_libs.lib_dir()))
for name in ("conduit", "conduit_relay", "conduit_blueprint"):
    if not any(f.startswith(f"lib{name}.") for f in libs):
        sys.exit(f"missing lib{name} in {libs}")
unwanted = [f for f in libs if f.startswith(("libhdf5", "libsilo", "libadios", "libz.", "libmpi"))]
if unwanted:
    sys.exit(f"unexpected libraries (no I/O libraries, no MPI): {unwanted}")
print("llnl-conduit-libs ok:", root)
