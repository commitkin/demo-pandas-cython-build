#!/bin/sh
set -eu
# Run in the prepared image with /case holding an upstream Git archive or release wheel.
case "$1" in
  *.whl) artifact="$1" ;;
  *)
    mkdir /tmp/cython-src /tmp/dist
    tar -xzf "$1" -C /tmp/cython-src --strip-components=1
    python -m pip wheel --no-index --find-links=/opt/commitkin/wheels --no-deps -w /tmp/dist /tmp/cython-src
    set -- /tmp/dist/*.whl
    artifact="$1"
    ;;
esac
export REPLAY_WHEEL="$artifact"
python -m unittest -v test_pandas_build
