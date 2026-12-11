#!/bin/sh
set -eu
# Run in the prepared image with /case holding an upstream Git archive or release wheel.
case "$1" in
  *.whl) artifact="$1" ;;
  *)
    mkdir /tmp/cython-archive /tmp/dist
    # Match the source file permissions produced by the Commitkin Python runner.
    python -c 'import sys, tarfile; tarfile.open(sys.argv[1]).extractall("/tmp/cython-archive", filter="data")' "$1"
    cd /tmp/cython-archive/*
    python -m pip wheel --no-index --find-links=/opt/commitkin/wheels --no-deps -w /tmp/dist .
    cd /consumer
    set -- /tmp/dist/*.whl
    artifact="$1"
    ;;
esac
export REPLAY_WHEEL="$artifact"
python -m unittest -v test_pandas_build
