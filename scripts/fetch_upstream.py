#!/usr/bin/env python3
"""Fetch and audit the upstream S1E runtime archive without executing it."""
import argparse
import hashlib
import json
import pathlib
import tarfile
import urllib.request

BASE = "https://raw.githubusercontent.com/oopuuu/AqaraS1E-Custom-GUI/main"
ARCHIVE = "s1e_custom_gui_latest.tar.gz"


def fetch(url: str, destination: pathlib.Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "S1E-Glass-CI"})
    with urllib.request.urlopen(request, timeout=60) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status} for {url}")
        with destination.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="dist/upstream")
    args = parser.parse_args()
    out = pathlib.Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    version_path = out / "version.json"
    archive_path = out / ARCHIVE
    fetch(f"{BASE}/version.json", version_path)
    metadata = json.loads(version_path.read_text(encoding="utf-8"))
    expected_size = int(metadata["tarball_size_bytes"])
    fetch(metadata.get("tarball_url") or f"{BASE}/release/{ARCHIVE}", archive_path)

    actual_size = archive_path.stat().st_size
    if actual_size != expected_size:
        raise SystemExit(f"Archive size mismatch: expected {expected_size}, got {actual_size}")

    members = []
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive.getmembers():
            path = pathlib.PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts:
                raise SystemExit(f"Unsafe archive path rejected: {member.name}")
            if member.issym() or member.islnk() or member.isdev() or not (member.isfile() or member.isdir()):
                raise SystemExit(f"Unsupported archive entry rejected: {member.name}")
            members.append({"name": member.name, "size": member.size,
                            "type": "file" if member.isfile() else "directory",
                            "mode": oct(member.mode)})

    digest = sha256(archive_path)
    (out / "SHA256SUMS").write_text(
        f"{digest}  {ARCHIVE}\\n{sha256(version_path)}  version.json\\n", encoding="utf-8")
    audit = {
        "upstream": "oopuuu/AqaraS1E-Custom-GUI",
        "upstream_ref": "main",
        "version": metadata.get("version"),
        "version_code": metadata.get("version_code"),
        "archive": ARCHIVE,
        "archive_size_bytes": actual_size,
        "sha256": digest,
        "archive_members": members,
        "note": "Archive validated, not executed. Runtime bundle only; not a complete firmware image."
    }
    (out / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"Audited upstream {audit['version']}: {len(members)} entries, sha256={digest}")


if __name__ == "__main__":
    main()
