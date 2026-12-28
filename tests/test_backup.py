"""The backup scripts (story 8.1), run against local repositories and a local server."""

import functools
import importlib.util
import shutil
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools" / "backup"


def find_bash():
    if sys.platform != "win32":
        return shutil.which("bash")
    # Windows' own bash.exe starts WSL; use the one that comes with git.
    git = shutil.which("git")
    for parent in Path(git).parents if git else []:
        if (parent / "bin" / "bash.exe").exists():
            return str(parent / "bin" / "bash.exe")
    return None


BASH = find_bash()


def git(repo, *args):
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.org"]
    return subprocess.run(
        ["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def commit(repo, message):
    git(repo, "commit", "--allow-empty", "-q", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def mirror(source, target):
    return subprocess.run(
        [BASH, (TOOLS / "mirror.sh").as_posix(), source.as_posix(), target.as_posix()],
        capture_output=True,
        text=True,
    )


@pytest.fixture
def repos(tmp_path):
    source, target = tmp_path / "source", tmp_path / "target.git"
    subprocess.run(["git", "init", "-q", "-b", "main", str(source)], check=True)
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(target)], check=True)
    commit(source, "one")
    return source, target


@pytest.mark.skipif(BASH is None, reason="needs bash")
def test_mirror_keeps_what_the_source_deletes(repos):
    source, target = repos
    git(source, "branch", "side")
    git(source, "tag", "v1")
    assert mirror(source, target).returncode == 0
    git(source, "branch", "-D", "side")
    git(source, "tag", "-d", "v1")
    assert mirror(source, target).returncode == 0
    assert git(target, "rev-parse", "side", "v1")


@pytest.mark.skipif(BASH is None, reason="needs bash")
def test_mirror_does_not_follow_a_rewrite(repos):
    source, target = repos
    old = commit(source, "two")
    assert mirror(source, target).returncode == 0
    git(source, "reset", "-q", "--hard", "HEAD~1")
    new = commit(source, "rewritten")

    result = mirror(source, target)

    assert result.returncode == 1, result.stdout + result.stderr
    assert git(target, "rev-parse", "main") == old
    assert git(target, "rev-parse", f"diverged/main-{new[:12]}") == new


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_compare_site(tmp_path):
    built, served = tmp_path / "built", tmp_path / "served"
    for root in (built, served):
        (root / "saying" / "a").mkdir(parents=True)
        (root / "saying" / "a" / "index.html").write_bytes(b"same")
    (built / ".vaderlore-site").write_bytes(b"not published")

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=served))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        compare = load("compare_site")
        argv = ["compare_site.py", str(built), f"http://127.0.0.1:{server.server_port}"]
        assert compare.main(argv) == 0
        (served / "saying" / "a" / "index.html").write_bytes(b"changed")
        assert compare.main(argv) == 1
        (served / "saying" / "a" / "index.html").unlink()
        assert compare.main(argv) == 1
    finally:
        server.shutdown()
