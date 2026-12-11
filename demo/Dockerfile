FROM quay.io/pypa/musllinux_1_2_x86_64@sha256:75327606c7666fc971bd9239c6b220fd205b4bb9563b588075164622609219ca
ENV PATH="/opt/python/cp313-cp313/bin:${PATH}" \
    NO_CYTHON_COMPILE=true SOURCE_DATE_EPOCH=1787414400 PYTHONHASHSEED=0 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
RUN test "$(gcc -dumpfullversion)" = 14.2.0 && test "$(python -V)" = "Python 3.13.15"
COPY requirements.txt /opt/demo/requirements.txt
RUN mkdir -p /opt/commitkin/wheels && python -m pip download --only-binary=:all: --require-hashes -r /opt/demo/requirements.txt -d /opt/commitkin/wheels
