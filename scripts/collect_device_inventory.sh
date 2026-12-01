#!/bin/sh
# Read-only S1E inventory collector. Writes only to /tmp; does not change device settings.
OUT="${1:-/tmp/s1e-glass-inventory.txt}"

{
    echo "===== S1E GLASS DEVICE INVENTORY ====="
    date 2>/dev/null
    echo
    echo "===== KERNEL ====="
    uname -a 2>/dev/null
    cat /proc/version 2>/dev/null
    echo
    echo "===== DEVICE TREE MODEL ====="
    if [ -r /proc/device-tree/model ]; then
        tr '\000' '\n' < /proc/device-tree/model
    else
        echo "not available"
    fi
    echo
    echo "===== CPU INFO (serial redacted) ====="
    if [ -r /proc/cpuinfo ]; then
        sed -E 's/^([[:space:]]*Serial[[:space:]]*:) .*/\1 <redacted>/I' /proc/cpuinfo
    fi
    echo
    echo "===== MEMORY ====="
    cat /proc/meminfo 2>/dev/null
    echo
    echo "===== MTD PARTITIONS ====="
    cat /proc/mtd 2>/dev/null
    echo
    echo "===== BLOCK PARTITIONS ====="
    cat /proc/partitions 2>/dev/null
    echo
    echo "===== MOUNTS ====="
    cat /proc/mounts 2>/dev/null
    echo
    echo "===== FILESYSTEM SPACE ====="
    df -h 2>/dev/null
    echo
    echo "===== FRAMEBUFFER ====="
    ls -l /dev/fb* 2>/dev/null
    echo
    echo "===== PWM ====="
    for d in /sys/class/pwm/pwmchip*; do
        [ -e "$d" ] || continue
        echo "-- $d"
        ls -la "$d" 2>/dev/null
        [ -r "$d/npwm" ] && cat "$d/npwm"
    done
    echo
    echo "===== INPUT DEVICES ====="
    ls -l /dev/input 2>/dev/null
    cat /proc/bus/input/devices 2>/dev/null
    echo
    echo "===== LED / BACKLIGHT ====="
    ls -la /sys/class/leds /sys/class/backlight 2>/dev/null
    echo
    echo "===== ARM LOADER AND COMMON LIBRARIES ====="
    ls -l /lib/ld* /lib/libc.so* /lib/libm.so* /lib/libdl.so* /lib/libpng* /lib/libz.so* 2>/dev/null
    echo
    echo "===== OS RELEASE ====="
    cat /etc/os-release 2>/dev/null
    echo
    echo "===== PROCESS LIST ====="
    ps 2>/dev/null
    echo
    echo "===== SOC SYSFS NODES ====="
    ls -la /sys/devices/soc0/soc 2>/dev/null
    echo
    echo "===== END ====="
} > "$OUT" 2>&1

chmod 600 "$OUT" 2>/dev/null
echo "Inventory saved to $OUT"
echo "Review it locally and redact any private values before sharing."
