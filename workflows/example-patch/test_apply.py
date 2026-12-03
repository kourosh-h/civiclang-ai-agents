import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def copy_sites(tmp_path):
    shutil.copytree(HERE / "demo-sites", tmp_path / "sites")
    return tmp_path / "sites" / "site-a", tmp_path / "sites" / "site-b"


def run(*sites):
    return subprocess.run([sys.executable, str(HERE / "apply.py"), *map(str, sites)], capture_output=True, text=True)


def test_one_patch_fits_two_drifted_sites(tmp_path):
    a, b = copy_sites(tmp_path)
    r = run(a, b)
    assert r.returncode == 0, r.stdout
    for site in (a, b):
        assert "It is totally fine." in (site / "src/feedback.js").read_text()


def test_running_twice_changes_nothing(tmp_path):
    a, b = copy_sites(tmp_path)
    run(a, b)
    before = (a / "src/feedback.js").read_text()
    r = run(a, b)
    assert r.returncode == 0 and "already applied" in r.stdout
    assert (a / "src/feedback.js").read_text() == before


def test_missing_anchor_leaves_the_site_untouched(tmp_path):
    a, _ = copy_sites(tmp_path)
    f = a / "src/feedback.js"
    f.write_text(f.read_text().replace("dont-know", "unknown"))
    before = f.read_text()
    r = run(a)
    assert r.returncode == 1 and "NOT changed" in r.stdout
    assert f.read_text() == before
