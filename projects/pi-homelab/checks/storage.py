import json
from shlex import quote

from pyinfra import host
from pyinfra.facts.files import Directory
from pyinfra.facts.server import Command

for mountpoint, expected in host.data.filesystems.items():
    command = f"findmnt --json --list --output TARGET,UUID,FSTYPE,VFS-OPTIONS --mountpoint {quote(mountpoint)}"
    output = host.get_fact(Command, command=command)
    if isinstance(output, list):
        output = "\n".join(output)

    mounts = json.loads(output)["filesystems"]
    if len(mounts) != 1:
        raise RuntimeError(f"{mountpoint}: expected one mount, found {len(mounts)}")

    actual = mounts[0]
    for field in ("uuid", "fstype"):
        if actual[field] != expected[field]:
            raise RuntimeError(f"{mountpoint}: expected {field}={expected[field]}, found {actual[field]}")

    if "rw" not in actual["vfs-options"].split(","):
        raise RuntimeError(f"{mountpoint}: expected a read-write mount")

    if "user" in expected:
        directory = host.get_fact(Directory, path=mountpoint)
        for field in ("user", "group"):
            if directory[field] != expected[field]:
                raise RuntimeError(f"{mountpoint}: expected {field}={expected[field]}, found {directory[field]}")

    print(f"OK {mountpoint}: {actual['fstype']} UUID={actual['uuid']} rw")
