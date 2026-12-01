# S1E Glass architecture

## Hybrid UI

Keep the upstream native framebuffer UI as the low-latency home surface. Add Glassworks-like capabilities as independent services and views rather than replacing the renderer wholesale.

| Layer | Responsibility | Preferred execution |
|---|---|---|
| Native UI | Home cards, gestures, settings, idle screen | S1E |
| HAL | framebuffer, touch, backlight, relay, sensors | S1E |
| HA bridge | WebSocket state, service calls, entity discovery | S1E, minimal footprint |
| Assist bridge | wake/voice request and response routing | HA / Unraid |
| Media/timers | music control, timers, announcements | HA / Unraid |
| OTA manager | metadata, hash/signature checks, staged update | S1E |
| Recovery | backup/restore and known-good runtime rollback | S1E + documented physical recovery |

## Hardware gate

Do not select an ARM cross compiler based only on a README claim. Capture the actual device's `/proc/cpuinfo`, ELF interpreter, libc, dynamic dependencies and kernel interfaces. The upstream README identifies SSD202D; other S1E board reports mention related SigmaStar parts. Confirm the exact silicon on the target unit before choosing `-mcpu`, float ABI or vendor SDK.

## Firmware levels

- Level 1: themes, images, layouts and configuration.
- Level 2: GUI executable and user-space services.
- Level 3: kernel, rootfs, bootloader and NAND partitions. Disabled until full source, partition map, vendor tools and tested recovery are available.
