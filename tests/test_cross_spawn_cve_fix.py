"""Guards the cross-spawn CVE bump (GHSA-ghv9-86vm-4v8m).

The client lockfile used to resolve cross-spawn 7.0.6, which the advisory
marks vulnerable. It must resolve to the fixed 7.1.0 release.
"""
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LOCKFILE = REPO_ROOT / "client" / "package-lock.json"


def test_cross_spawn_resolves_to_fixed_version():
    packages = json.loads(LOCKFILE.read_text())["packages"]
    entry = packages["node_modules/cross-spawn"]

    assert entry["version"] == "7.1.0"
    assert entry["resolved"] == (
        "https://registry.npmjs.org/cross-spawn/-/cross-spawn-7.1.0.tgz"
    )
    assert entry["integrity"] == (
        "sha512-/PHUIV1x/hZLpJN8KmyV2aYkT8pll4RjQ59TmhwkL/9B4HdOtlBQ2pos6iB2cfVRzpGHk3HXlRa8sdVYrPjIYw=="
    )
