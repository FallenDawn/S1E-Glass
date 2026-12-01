# Runtime binary and startup audit: upstream v2.8.1

Date: 2026-12-01
Source: `oopuuu/AqaraS1E-Custom-GUI`, release archive `s1e_custom_gui_latest.tar.gz`
Upstream archive size: 3,174,011 bytes
SHA-256: `d6f88f0d813df6c4dfe54b2083bebc69c45be7832b1c04effd9a567aed75e739`

This is static inspection only. None of the binaries or startup scripts were executed.

## 1. Archive inventory

The archive contains 30 entries, including:

| File | Size | Role / observation |
|---|---:|---|
| `s1e_standalone_app` | 522,784 | Main native GUI executable |
| `ha_daemon` | 50,068 | Home Assistant WebSocket / state daemon |
| `api.cgi` | 81,380 | Web configuration and control API |
| `snap_fast` | 7,784 | Framebuffer snapshot helper |
| `safe_png_recv` | 7,372 | PNG receive helper |
| `http_body_strip` | 5,900 | HTTP response body helper |
| `index.html` | 415,345 | Web administration frontend |
| `post_init.sh` | 18,455 | Startup integration script |
| `fetch_https.sh` | 1,769 | Runtime download helper |
| `ha_cards.json`, `layout_p0.json`, `sys_settings.json` | varies | UI / device configuration |
| `font_*.bin`, `hanzi_*.bin`, `digits_*.bin`, `emojis_compact.bin` | varies | Font and UI assets |

No native GUI C/C++ source, Makefile, CMake project, vendor SDK or complete rootfs/NAND image recipe was found in this archive.

## 2. ELF ABI findings

The inspected executables are 32-bit little-endian ARM EABI5, ARMv7-A application profile, and request the interpreter:

`/lib/ld-linux-armhf.so.3`

The main GUI, `ha_daemon` and `api.cgi` advertise VFP-register argument passing (hard-float), VFPv3 and NEONv1 in their ARM attributes. The small helper binaries do not advertise VFP-register argument passing and have different ABI flags. Do not assume every executable was built with identical floating-point flags.

The main GUI dynamically needs:
- `libdl.so.2`
- `libc.so.6`
- `libm.so.6`
- `libpng16.so.16`
- `libz.so.1`

The inspected daemon and CGI binaries need glibc runtime components including `libdl`, `libc` and `libm`.

### Build implication

A candidate toolchain is an ARMv7-A GNU/Linux glibc toolchain with the matching armhf loader and library ABI, but this is not yet a reproducible build target. Before selecting a compiler/sysroot, capture the actual panel's loader, glibc version, installed shared libraries, kernel and SoC information. The ELF attributes say ARMv7-A/VFPv3/NEONv1; they do not prove the exact SigmaStar part number.

## 3. Hardware and runtime interfaces discovered in strings/scripts

Static strings and startup script references indicate use of:
- framebuffer: `/dev/fb0`
- backlight PWM: `/sys/class/pwm/pwmchip0/pwm0/{period,duty_cycle,enable}`
- beeper: `/sys/devices/soc0/soc/soc:beeper/play`
- Wi-Fi: `wlan0`, `wpa_cli`, `udhcpc`
- IPC / switch / HomeKit: `ubus`, `ubusd`, `homekit` and vendor daemons
- configuration and state under `/data/scripts` and `/tmp`

`ha_daemon` contains Home Assistant WebSocket protocol strings including `/api/websocket`, state-change subscriptions and relay state publication. The native app also references the HA config, card definitions, layout and system settings files.

These are useful integration points for the Hybrid architecture. Do not replace the vendor HAL or relay services until each behavior is mapped on the actual panel.

## 4. Critical startup security finding

The upstream `post_init.sh` contains a root remote-shell bootstrap:
- writes a fixed root password hash into temporary `/etc/passwd` and `/etc/shadow` files;
- bind-mounts those files over the system account databases;
- starts `telnetd` listening on TCP port 23 with `/bin/sh` as the login shell.

This creates a high-risk remote root access path using a credential verifier embedded in a public script. **Do not run or redistribute this startup script unchanged.** S1E Glass must remove the Telnet bootstrap entirely, keep remote maintenance disabled by default, and use an authenticated, explicitly enabled maintenance channel if one is genuinely needed.

The same startup script changes mounts, launches web and vendor services, changes PWM state, disables the stock GUI processes and starts the custom native GUI. It is not a harmless asset installer.

The upstream `install.sh` launches `post_init.sh` in the background after installing the archive, so the Telnet bootstrap is part of the normal installation path, not merely an unused script. The installer also downloads with curl's TLS verification disabled (`-k`), accepts an archive after only `tar -tzf` succeeds, and extracts it without an independent checksum/signature check or a path traversal audit. It may download its curl binary over plain HTTP.

## 5. Additional security review required

- The native GUI contains a `wget --no-check-certificate` command for notification image retrieval.
- The runtime download helper uses `openssl s_client` and must be checked for certificate and hostname verification behavior.
- The earlier upstream installer uses `curl -k` and has an HTTP fallback for acquiring curl.
- `api.cgi` contains strings associated with reset/cleanup actions that remove configuration directories and reboot. This is a static string finding; the exact route, authorization and confirmation behavior still require endpoint-level analysis.
- The web administration interface and CGI need an authorization/CSRF review before exposure beyond a trusted LAN.

## 6. S1E Glass policy

1. Never execute upstream `post_init.sh` as-is.
2. Do not expose Telnet or an unauthenticated root shell.
3. Keep the vendor relay/HomeKit stack intact in the first integration phase.
4. Replace insecure download paths with TLS certificate verification, signed manifests and SHA-256 checks.
5. Audit all CGI actions, especially reset, reboot, file write and relay-control operations.
6. Do not create a full firmware image until the exact board, partition layout, boot chain, rootfs and recovery route are documented and backed up.
