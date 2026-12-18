"""Checks of an installed llnl-conduit wheel (with llnl-conduit-libs)."""
import os
import sys
import tempfile

import numpy as np

import conduit
import conduit.blueprint
import conduit.relay
import conduit_libs

# Keep the Nodes that about() returns: a child of a temporary Node does not
# keep its parent alive (a known Conduit Python issue).
about = conduit.about()
print("conduit", about["version"], "from", os.path.dirname(conduit.__file__))
print("libraries from", conduit_libs.lib_dir())

n = conduit.Node()
n["a/b/c"] = np.arange(10, dtype=np.float64)
n["a/b/d"] = "text"
assert n["a/b/c"].sum() == 45.0 and n["a/b/d"] == "text"

mesh = conduit.Node()
conduit.blueprint.mesh.examples.braid("hexs", 3, 3, 3, mesh)
info = conduit.Node()
assert conduit.blueprint.mesh.verify(mesh, info), info.to_yaml()

relay_about = conduit.relay.io.about()
protocols = relay_about["protocols"]
print("relay protocols:", {k: protocols[k] for k in protocols.child_names()})
assert protocols["hdf5"] == "disabled", "no I/O libraries in these wheels"

with tempfile.TemporaryDirectory() as d:
    for protocol in ("conduit_json", "conduit_base64_json", "conduit_bin"):
        path = os.path.join(d, "mesh." + protocol)
        conduit.relay.io.save(mesh, path, protocol)
        back = conduit.Node()
        conduit.relay.io.load(back, path, protocol)
        assert not mesh.diff(back, conduit.Node()), protocol
print("llnl-conduit ok, Python", sys.version.split()[0])
