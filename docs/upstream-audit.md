# Upstream audit notes

Repository: https://github.com/oopuuu/AqaraS1E-Custom-GUI

Observed repository root entries include `README.md`, `imgs/`, `install.sh`, `release/`, `tools/` and `version.json`.

Observed release artifact: `release/s1e_custom_gui_latest.tar.gz`.

Observed helper tools: `tools/anim_generator.py` and `tools/convert_gif_to_anim.py`.

The upstream README describes runtime ELF executables (including `s1e_standalone_app`, `ha_daemon`, `api.cgi` and `snap_fast`) and states that the release archive contains runtime artifacts rather than source code. The inspected tree did not contain a C/C++ source tree, Makefile, CMakeLists.txt or complete image build definition.

The installer uses `curl -k` and may fetch curl over plain HTTP. S1E Glass must not inherit that behavior. New install/OTA logic must use certificate validation, cryptographic integrity verification, device/ABI compatibility checks, backups, staged writes, health checks and rollback.

CI validates the downloaded archive's byte size against upstream metadata, gzip/tar readability, path traversal and non-regular entries. This is an integrity/safety audit, not a cryptographic signature verification of upstream provenance.
