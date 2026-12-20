# Deployment

Run commands from `projects/pi-homelab` on a Mac with `uv` and Lima.
[deploy.py](deploy.py) defines the order for both targets. The inventory selects the host
and its filesystems.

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
- `./lab/test-recreate.sh --destroy-test-vm` **deletes both**, rebuilds the lab and prints a second plan for review.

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

## Hermes

The deploy leaves a new Gateway disabled and preserves an existing service’s state.
Configure the agent, credentials and sandbox before enabling the Gateway as `hermes`.
Keep secrets out of Git. Run `hermes update` manually as `hermes` to upgrade.
