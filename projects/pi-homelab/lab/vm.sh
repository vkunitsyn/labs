#!/bin/sh
set -eu

cd "$(dirname "$0")/.."

vm=pi-homelab
disk=pi-homelab-data

expected_uuid() {
    uv run python - <<'PY'
from runpy import run_path
from uuid import UUID

(host,) = run_path("inventories/vm.py")["debian_vm"]
print(UUID(host[1]["filesystems"]["/mnt/ssd"]["uuid"]))
PY
}

read_lima_state() {
    instances=$(limactl list --format '{{.Name}} {{.Status}}')
    vm_state=$(printf '%s\n' "$instances" | awk -v vm="$vm" '$1 == vm {print $2}')

    disks=$(limactl disk list)
    disk_exists=$(printf '%s\n' "$disks" | awk -v disk="$disk" '$1 == disk {print "yes"}')
}

guest_storage() {
    limactl shell --workdir=/ "$vm" sudo sh -eu -s -- "$1" "$2" <<'GUEST'
action=$1
uuid=$2

. /etc/os-release
test "$ID" = debian
test "$VERSION_ID" = 13
test "$(uname -m)" = aarch64
test "$(cat /proc/1/comm)" = systemd

if device=$(blkid -U "$uuid"); then
    type=$(blkid -s TYPE -o value "$device")
    if [ "$type" != ext4 ]; then
        echo "Expected ext4 for UUID=$uuid, found $type on $device." >&2
        exit 1
    fi
elif [ "$action" = initialize ]; then
    # The lab VM has one 8 GiB system disk and one 2 GiB data disk.
    device=/dev/vdb
    size=$(lsblk -bdnr -o SIZE "$device")
    types=$(lsblk -nr -o TYPE "$device")
    mounts=$(lsblk -nr -o MOUNTPOINTS "$device")
    signatures=$(wipefs --no-act --noheadings --output TYPE "$device")

    if [ "$size" != 2147483648 ] || [ "$types" != disk ] ||
       [ -n "$mounts" ] || [ -n "$signatures" ]; then
        echo "Expected a blank, unmounted 2 GiB disk at $device. Stopping." >&2
        lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS "$device" >&2
        exit 1
    fi

    mkfs.ext4 -L homelab-data -U "$uuid" "$device"
    test "$(blkid -s UUID -o value "$device")" = "$uuid"
else
    echo "Missing test filesystem: UUID=$uuid" >&2
    exit 1
fi

printf 'OK: Debian %s, aarch64, systemd\n' "$VERSION_ID"
printf 'OK: %s ext4 UUID=%s\n' "$device" "$uuid"
GUEST
}

case "${1:-}" in
    create)
        uuid=$(expected_uuid)
        read_lima_state

        action=check
        if [ -z "$disk_exists" ]; then
            if [ -n "$vm_state" ]; then
                echo "The existing instance is missing its named data disk: $disk" >&2
                exit 1
            fi
            limactl disk create "$disk" --size 2GiB --format raw
            action=initialize
        fi

        case "$vm_state" in
            "")
                limactl start --tty=false \
                    --name="$vm" --vm-type=vz --cpus=2 --memory=4 --disk=8 \
                    --mount-none --containerd=none \
                    --set '.additionalDisks = [{"name":"pi-homelab-data","format":false}]' \
                    template:debian-13
                ;;
            Stopped)
                limactl start --tty=false "$vm"
                ;;
            Running)
                printf 'Using running instance %s\n' "$vm"
                ;;
            *)
                echo "Unexpected state for $vm: $vm_state" >&2
                exit 1
                ;;
        esac

        guest_storage "$action" "$uuid"
        ;;
    check)
        uuid=$(expected_uuid)
        guest_storage check "$uuid"
        ;;
    destroy)
        read_lima_state
        case "$vm_state" in
            Running) limactl stop "$vm" ;;
            Stopped|"") ;;
            *)
                echo "Unexpected state for $vm: $vm_state" >&2
                exit 1
                ;;
        esac
        if [ -n "$vm_state" ]; then
            limactl delete "$vm"
        fi
        if [ "$disk_exists" = yes ]; then
            limactl disk delete "$disk"
        fi
        ;;
    *)
        echo 'Usage: lab/vm.sh {create|check|destroy}' >&2
        exit 2
        ;;
esac
