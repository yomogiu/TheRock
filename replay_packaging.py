"""Replay the changed BLAS descriptor with one fixed production wheel payload."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import sysconfig
import tempfile

REVS = {
    "parent": "94675052fd427fd2cc6ec9180079b3a0dc7d26b2",
    "submitted": "9920b8dafc1dd086f2520b8adb7f1bcf1bbb8dac",
    "revert": "50e0903c994a63f29d06a368786b471d499ae36e",
}
sha = REVS[sys.argv[1]]
site = Path(sysconfig.get_path("purelib"))
libraries = site / "_rocm_sdk_libraries_gfx950_dcgpu"
relative = Path("share/hipblaslt/tensilelite")
stage = Path("math-libs/BLAS/hipBLASLt/stage")
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    source = root / "source"
    subprocess.run(["git", "init", "-q", source], check=True)
    subprocess.run(["git", "-C", source, "fetch", "-q", "--depth=1", "https://github.com/ROCm/TheRock.git", sha], check=True)
    subprocess.run(["git", "-C", source, "checkout", "-q", "FETCH_HEAD"], check=True)
    test = Path("rocm_sdk/tests/libraries_test.py")
    assert (source / "build_tools/packaging/python/templates/rocm/src" / test).read_bytes() == (site / test).read_bytes()
    incoming = root / "inputs" / stage / relative
    incoming.parent.mkdir(parents=True)
    # Use the genuine shipped binary, keeping source inputs constant for all revisions.
    shutil.move(libraries / relative, incoming)
    binary, = incoming.rglob("_rocisa.abi3.so")
    print("Input binary SHA-256", hashlib.sha256(binary.read_bytes()).hexdigest(), flush=True)
    output = root / "selected"
    output.mkdir()
    subprocess.run([sys.executable, source / "build_tools/fileset_tool.py", "artifact",
                    "--root-dir", root / "inputs", "--descriptor", source / "math-libs/BLAS/artifact-blas.toml",
                    "--artifact-name", "blas", "test", output], check=True)
    selected = output / stage / relative
    if selected.exists():
        shutil.copytree(selected, libraries / relative)
    print("Source revision", sha, "selected extensions", list((libraries / relative).rglob("_rocisa*.so")), flush=True)
