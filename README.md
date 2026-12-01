# S1E Glass

Hybrid native GUI + Glassworks-inspired smart-panel platform for Aqara S1E.

## Current build status

This initial commit establishes a reproducible upstream runtime audit and packaging pipeline.
It does **not** build a complete NAND image. The inspected upstream repository exposes a runtime
archive and helper scripts, but no native GUI source tree or complete firmware build system.

### CI pipeline

1. Fetch upstream version metadata and runtime archive over HTTPS.
2. Verify archive size, gzip/tar integrity and reject unsafe archive paths.
3. Generate SHA-256 checksums and a machine-readable audit manifest.
4. Package the audited runtime bundle as a GitHub Actions artifact.
5. Publish the runtime bundle on version tags.
6. Reserve a fail-closed entry point for a future real firmware build.

## Layout

- `.github/workflows/ci.yml`: audit, package, optional full firmware build and release
- `scripts/fetch_upstream.py`: HTTPS fetch and archive validation
- `firmware/`: future reproducible firmware build system
- `docs/`: architecture, hardware and upstream audit notes

## Important limitations

- Runtime package != complete firmware image.
- Do not flash NAND, bootloader, kernel or rootfs from this project yet.
- Confirm the actual SoC, ABI, libc, dynamic dependencies, framebuffer/touch interfaces,
  partition map and recovery path on the target S1E before choosing a toolchain.
- Preserve Aqara local switch and HomeKit services. Changes to `ha_master`, `ha_basis`,
  `ha_driven`, `ha_agent` and related stock services need device-level validation.
- The upstream installer is not reused because its transport behavior includes insecure TLS
  verification bypass and an HTTP fallback for obtaining curl.

## Device inventory

A read-only collector is provided at `scripts/collect_device_inventory.sh`. Run it on the panel and inspect the output locally before sharing:

```sh
sh collect_device_inventory.sh
```

It writes `/tmp/s1e-glass-inventory.txt` and does not upload anything. Keep the output private until you have redacted device identifiers and any sensitive values.

You can also run these individual read-only commands:

```sh
uname -a
cat /proc/cpuinfo
cat /proc/meminfo
cat /proc/mtd
mount
df -h
ls -l /dev/fb*
ls -l /sys/class/pwm/
find /lib -name '*.so*' 2>/dev/null
ps
```

Do not publish Wi-Fi credentials, HA tokens, serial numbers, MAC addresses or other secrets.

## Target architecture

- Native S1E renderer and low-memory card UX remain the primary UI.
- Glassworks-inspired capabilities are added as separate services and views: HA integration,
  Assist bridge, notifications, timers, media controls, presence-aware idle screen and OTA.
- Heavy speech, media indexing and automation work should run on Home Assistant / Unraid.
- Full firmware output is a later milestone requiring source, vendor toolchain and partition data.

## Audit results

- [Runtime binary and startup security audit](docs/binary-audit-v2.8.1.md)
- [Upstream repository inventory](docs/upstream-audit.md)

## Upstream

https://github.com/oopuuu/AqaraS1E-Custom-GUI

The upstream README declares MIT. Retain attribution and verify licenses for bundled assets
before redistribution.
