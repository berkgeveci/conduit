"""Checks of an installed llnl-conduit-libs wheel."""
import os
import re
import shutil
import subprocess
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

# The third-party code compiled into Conduit's libraries (libyaml, libb64,
# civetweb) must not be exported: another copy in the same process could
# otherwise take its calls (Linux) or clash with it.
FOREIGN_C = re.compile(r"^_?(yaml_|base64_|mg_)")
FOREIGN_CXX = re.compile(r"^(?:(?:typeinfo name for|typeinfo for|vtable for|VTT for) )?"
                         r"(?:[\w:<>,* ]+ )?Civet(?:Server|Handler|WebSocketHandler|Exception|Callbacks)\b")
nm, cxxfilt = shutil.which("nm"), shutil.which("c++filt")
if nm is None:
    print("no nm: exported symbols not checked")
else:
    for f in libs:
        path = os.path.join(conduit_libs.lib_dir(), f)
        if os.path.islink(path) or not f.startswith("libconduit"):
            continue
        cmd = [nm, "-gU", path] if sys.platform == "darwin" else [nm, "-D", "--defined-only", path]
        names = [ln.split()[-1] for ln in subprocess.check_output(cmd, text=True).splitlines()
                 if len(ln.split()) >= 3]
        bad = [n for n in names if FOREIGN_C.match(n)]
        if cxxfilt:
            demangled = subprocess.run([cxxfilt], input="\n".join(names), text=True,
                                       capture_output=True).stdout.splitlines()
            bad += [d for d in demangled if FOREIGN_CXX.match(d)]
        if bad:
            sys.exit(f"{f} exports third-party symbols: {bad[:10]} ({len(bad)} in all)")
    print("no third-party symbols exported")
print("llnl-conduit-libs ok:", root)
