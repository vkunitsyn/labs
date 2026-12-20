# Deployment

Run commands from `projects/pi-homelab` on a Mac with `uv` and Lima.
[deploy.py](deploy.py) defines the order for both targets. The inventory selects the host
and its filesystems.

## Kernel prerequisites

Both targets need the cgroup v2 `cpu` and `memory` controllers. The deploy checks
`/sys/fs/cgroup/cgroup.controllers` before making changes.

On Raspberry Pi OS, if `memory` is missing, back up `/boot/firmware/cmdline.txt` and
append the missing flags `cgroup_memory=1 cgroup_enable=memory` to its **single line**.
Keep the other boot arguments intact. Reboot and run the preview again.
If both controllers are available, leave the boot settings alone.

## Test in Lima

```sh
./lab/vm.sh create
uv run pyinfra inventories/vm.py deploy.py --yes
uv run pyinfra inventories/vm.py checks/storage.py --dry
uv run pyinfra inventories/vm.py deploy.py --yes
```

The second deployment should report no changes. The Debian VM tests the ext4 mount
and skips the Pi's exFAT partition and swap configuration.

- `limactl stop pi-homelab` keeps the disks. Run `./lab/vm.sh create` to resume.
- `./lab/vm.sh destroy` **deletes the VM and its data disk**.
- `./lab/test-recreate.sh --destroy-test-vm` **deletes both**, rebuilds the lab, checks services after reboot and fails if a second deploy changes anything.

## Deploy to the Pi

Check the SSH alias `pi`, sudo access and the UUIDs in [inventories/pi.py](inventories/pi.py).
The Pi needs preformatted partitions. Preview the changes first.

```sh
uv run pyinfra inventories/pi.py deploy.py --dry
```

After reviewing the plan, apply it and verify both mounts.

```sh
uv run pyinfra inventories/pi.py deploy.py
uv run pyinfra inventories/pi.py checks/storage.py --dry
```

If the `rpi-swap` configuration changed, reboot the Pi when convenient to apply it.

## Activate Hermes on a fresh Pi

Pyinfra configures the [sandbox](provision/hermes_sandbox.py) and installs the Gateway
without enabling it. Skip this step on the VM and on an already configured Pi.

Run the block on the Mac. Enter credentials only at the interactive prompts. Choose the
model provider and messaging channel, restrict access to your own account and decline
any offer to reinstall or start the service. Confirm activation after checking the allowlist.

```sh
ssh -t pi '
  runtime=/run/user/$(id -u hermes) &&
  sudo -Hu hermes env XDG_RUNTIME_DIR="$runtime" DBUS_SESSION_BUS_ADDRESS="unix:path=$runtime/bus" bash -ec "
    if systemctl --user is-active --quiet hermes-gateway.service; then
      echo Gateway already active
      exit 0
    fi
    cd ~
    umask 077
    .local/bin/hermes setup model
    .local/bin/hermes setup gateway
    if test -f .hermes/.env; then chmod 600 .hermes/.env; fi
    read -rp \"Allowlist verified. Start Gateway? [y/N] \" answer
    [[ \$answer == y ]] || exit 0
    systemctl --user enable --now hermes-gateway.service
    systemctl --user is-enabled hermes-gateway.service
    systemctl --user is-active hermes-gateway.service
  "
'
```

Expect `enabled` and `active`. Send a test message from the allowed account to verify delivery.
Keep credentials on the Pi and out of Git. Run `hermes update` manually as `hermes` to upgrade.
