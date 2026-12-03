"""Replay the changed BLAS descriptor with one fixed production wheel payload."""
from pathlib import Path
import hashlib
import re
import urllib.request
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
    # Evaluate the submodule's real install condition with the superproject's
    # option and a prebuilt stage. Only the native libraries enter the SDK test.
    pin = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD:rocm-libraries"], text=True).strip()
    upstream = urllib.request.urlopen(f"https://raw.githubusercontent.com/ROCm/rocm-libraries/{pin}/projects/hipblaslt/CMakeLists.txt").read().decode()
    flag = "HIPBLASLT_INSTALL_TENSILELITE_TEST_ARTIFACTS"
    option = re.search(r"option\("+flag+r"\s+[^)]+\)", upstream).group()
    guard = re.search(r"if\("+flag+r" AND NOT WIN32\)", upstream).group()
    assert "TARGETS _rocisa" in upstream.split(guard, 1)[1]
    args = re.findall(r"-D"+flag+r"=\S+", (source / "math-libs/BLAS/CMakeLists.txt").read_text())
    # THEROCK_BUILD_TESTING is enabled in the CI build.
    gate = root / "gate.cmake"
    gate.write_text("cmake_minimum_required(VERSION 3.25)\n"+option+"\n"+guard+"\nfile(WRITE enabled ON)\nendif()\n")
    subprocess.run(["cmake", *[a.replace("${THEROCK_BUILD_TESTING}", "ON") for a in args], "-P", gate], cwd=root, check=True)
    enabled = (root / "enabled").exists()
    print("Submodule", pin, "CMake args", args, "install enabled", enabled, flush=True)
    if not enabled:
        shutil.move(incoming, root / "unstaged")
    output = root / "selected"
    subprocess.run([sys.executable, source / "build_tools/fileset_tool.py", "artifact",
                    "--root-dir", root / "inputs", "--descriptor", source / "math-libs/BLAS/artifact-blas.toml",
                    "--artifact-name", "blas", "lib", output], check=True)
    selected = output / stage / relative
    if selected.exists():
        shutil.copytree(selected, libraries / relative)
    shipped = list((libraries / relative).rglob("_rocisa*.so"))
    assert bool(shipped) == enabled, (shipped, enabled)
    print("Source revision", sha, "selected extensions", shipped, flush=True)
