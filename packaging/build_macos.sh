#!/bin/bash
# Build and test the macOS wheels on a Mac, the way cibuildwheel would, without
# installing python.org Pythons (uv provides the interpreters):
#
#   packaging/build_macos.sh OUTDIR [VERSION_SUFFIX]
#
# Builds llnl-conduit-libs (py3-none) and llnl-conduit (cp311-abi3) for macOS
# 11.0 and later on this Mac's architecture, repairs them with delocate as
# pyproject.toml's cibuildwheel settings do, audits the abi3 wheel, and tests
# both in fresh venvs (Python 3.11 and 3.13) and from C++. The wheels land in
# OUTDIR/wheelhouse; attach them to a GitHub release to publish them with the
# Linux wheels (.github/workflows/wheels.yml, input macos-release).
# VERSION_SUFFIX is a pre-release suffix such as .dev1, as the workflow takes.
set -euo pipefail
OUT=$(mkdir -p "$1" && cd "$1" && pwd)
SUFFIX=${2:-}
SRC=$(cd "$(dirname "$0")/.." && pwd)
ARCH=$(uname -m)
export MACOSX_DEPLOYMENT_TARGET=11.0

rm -rf "$OUT/src" "$OUT/raw" "$OUT/wheelhouse" "$OUT/test"
mkdir -p "$OUT/raw" "$OUT/wheelhouse" "$OUT/test"
# a copy of the sources, so that a version suffix never touches the checkout
rsync -a --exclude .git "$SRC/" "$OUT/src/"
if [ -n "$SUFFIX" ]; then
  [[ "$SUFFIX" =~ ^(\.dev[0-9]+|(a|b|rc)[0-9]+(\.dev[0-9]+)?)$ ]] || \
    { echo "version suffix must be a pre-release such as .dev1, a1, rc1"; exit 1; }
  for p in "$OUT"/src/packaging/llnl-conduit-libs/pyproject.toml "$OUT"/src/packaging/llnl-conduit/pyproject.toml; do
    sed -i '' "s/^result = \"{value}\"$/result = \"{value}$SUFFIX\"/" "$p"
    grep -q "{value}$SUFFIX" "$p"
  done
fi

uv build --wheel --python 3.12 "$OUT/src/packaging/llnl-conduit-libs" -o "$OUT/raw"
uv build --wheel --python 3.11 "$OUT/src/packaging/llnl-conduit" -o "$OUT/raw"

# as [tool.cibuildwheel.macos] in the two pyproject.toml files
uvx --from delocate delocate-wheel --require-archs "$ARCH" -w "$OUT/wheelhouse" -v \
    "$OUT"/raw/llnl_conduit_libs-*.whl
uvx --from delocate delocate-wheel --require-archs "$ARCH" --exclude libconduit \
    --ignore-missing-dependencies --no-sanitize-rpaths -w "$OUT/wheelhouse" -v \
    "$OUT"/raw/llnl_conduit-[0-9]*.whl
uvx abi3audit --strict --report "$OUT"/wheelhouse/llnl_conduit-[0-9]*.whl > "$OUT/abi3audit.json"

# as a user would: fresh venvs (no uv cache: a rebuilt wheel keeps its name)
cd "$OUT/test"
for v in 3.11 3.13; do
  uv venv -q --python $v "venv$v"
  uv pip install -q --no-cache --python "venv$v/bin/python" --find-links "$OUT/wheelhouse" \
      $( [ -n "$SUFFIX" ] && echo --prerelease=allow ) llnl-conduit
  "venv$v/bin/python" -I "$SRC/packaging/tests/check_libs.py"
  "venv$v/bin/python" -I "$SRC/packaging/tests/test_conduit.py"
done
cmake -S "$SRC/packaging/tests/consumer" -B consumer \
      -DConduit_DIR="$(venv3.13/bin/python -m conduit_libs --cmake-dir)"
cmake --build consumer
./consumer/consumer
ls -l "$OUT/wheelhouse"
