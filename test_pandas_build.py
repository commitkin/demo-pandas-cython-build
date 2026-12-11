"""Run the two affected extension targets from pandas' original Meson project."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import unittest
import zipfile

DEMO = Path(__file__).resolve().parent / "demo"
PANDAS = "1026aa1ba6d03bfcbfc6e8981c37f56823017c4c"


def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


class PandasSourceBuild(unittest.TestCase):
    def test_linux_musl_extensions(self):
        archive = Path(os.environ.get("REPLAY_WHEEL", "/inputs/change.whl")).resolve()
        expected = hashlib.sha256(archive.read_bytes()).hexdigest()
        source = DEMO / "pandas-1026aa1.tar.gz"
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                         "c0b37585b51a5a572ed738b8fee1010309205bb59d424c378f4c5b7e8f9468ae")
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            with tarfile.open(source) as packed:
                packed.extractall(work, filter="data")
            pandas = work / ("pandas-" + PANDAS)
            if os.environ.get("APPLY_PANDAS_FIX") == "1":
                run("git", "apply", "--check", DEMO / "pandas-66943.diff", cwd=pandas)
                run("git", "apply", DEMO / "pandas-66943.diff", cwd=pandas)
            shutil.copytree(DEMO / "packagecache", pandas / "subprojects/packagecache")
            with zipfile.ZipFile(archive) as wheel:
                info, = [name.split("/")[0] for name in wheel.namelist() if name.endswith(".dist-info/WHEEL")]
                descriptor = wheel.read(info + "/WHEEL").decode()
                tag, = [s.removeprefix("Tag: ") for s in descriptor.splitlines() if s.startswith("Tag: ")]
            incoming = work / (info.removesuffix(".dist-info") + "-" + tag + ".whl")
            incoming.symlink_to(archive)
            envdir = work / "build-env"
            run(sys.executable, "-m", "venv", envdir)
            python = envdir / "bin/python"
            env = dict(os.environ, PATH=str(envdir / "bin")+":"+os.environ["PATH"], VIRTUAL_ENV=str(envdir))
            requirements = tomllib.loads((pandas/"pyproject.toml").read_text())["build-system"]["requires"]
            report = work / "install.json"
            run(python, "-m", "pip", "install", "--no-index", "--find-links=/opt/commitkin/wheels",
                "--report", report, incoming, *requirements, "ninja", env=env)
            cython, = [row for row in json.loads(report.read_text())["install"] if row["metadata"]["name"].lower()=="cython"]
            self.assertEqual(cython["download_info"]["archive_info"]["hashes"]["sha256"], expected)
            self.assertTrue(cython["is_direct"])
            run(python, "-c", "import Cython,sys; print('isolated Cython:', Cython.__version__, Cython.__file__); assert Cython.__file__.startswith(sys.prefix + '/')", env=env)
            print(f"pandas={PANDAS} fix={os.environ.get('APPLY_PANDAS_FIX','0')} isolated Cython wheel sha256={expected}", flush=True)
            run("meson", "setup", "build", "--werror", "--wrap-mode=nodownload", cwd=pandas, env=env)
            targets = json.loads((pandas/"build/meson-info/intro-targets.json").read_text())
            outputs = [Path(t["filename"][0]).relative_to(pandas/"build") for t in targets if t["name"] in {"tzconversion","parsers"}]
            self.assertEqual(len(outputs), 2)
            proc = subprocess.run(["ninja", "-C", "build", "-v", "-j2", "-k0", *outputs], cwd=pandas, env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            print(proc.stdout, flush=True)
            if proc.returncode:
                errors = sorted({line.split("error: ",1)[1] for line in proc.stdout.splitlines() if "error: " in line})
                self.fail("\n".join(errors) or f"ninja exited {proc.returncode}")
            self.assertTrue(all((pandas/"build"/out).is_file() for out in outputs))


if __name__ == "__main__":
    unittest.main()
