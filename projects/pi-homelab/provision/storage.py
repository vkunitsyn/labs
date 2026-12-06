import json
from shlex import quote

from pyinfra import host
from pyinfra.facts.server import Command
from pyinfra.operations import files, server, systemd


def read(command):
    output = host.get_fact(Command, command=command, _sudo=True)
    if isinstance(output, list):
        return "\n".join(output)
    return output or ""


mounts = json.loads(read("findmnt --json --list -o TARGET,UUID,FSTYPE,VFS-OPTIONS"))["filesystems"]

for path, spec in host.data.filesystems.items():
    uuid = spec["uuid"]
    fstype = spec["fstype"]
    source = f"UUID={uuid}"

    device = read(f"blkid -U {quote(uuid)}").strip()
    actual_type = read(f"blkid -s TYPE -o value {quote(device)}").strip()
    if actual_type != fstype:
        raise RuntimeError(f"{path}: expected {fstype}, found {actual_type} on {device}")

    related_mounts = [m for m in mounts if m["target"] == path or m.get("uuid") == uuid]
    if related_mounts:
        if len(related_mounts) != 1:
            raise RuntimeError(f"{path}: conflicting active mounts for {source}")
        mount = related_mounts[0]
        if (mount["target"], mount["uuid"], mount["fstype"]) != (path, uuid, fstype):
            raise RuntimeError(f"{path}: unexpected active filesystem for {source}")
        if "rw" not in mount["vfs-options"].split(","):
            raise RuntimeError(f"{path}: expected a read-write mount")
    else:
        state = read(
            f"p={quote(path)}; "
            'if [ -L "$p" ]; then echo symlink; '
            'elif [ -d "$p" ]; then find "$p" -mindepth 1 -maxdepth 1 '
            r"-printf 'nonempty\n' -quit; "
            'elif [ -e "$p" ]; then echo non-directory; fi'
        ).strip()
        if state:
            raise RuntimeError(f"{path}: cannot mount over {state}")

    fields = [source, path, fstype, spec["options"], str(spec["dump"]), str(spec["passno"])]
    rows = read(
        f"awk -v target={quote(path)} -v source={quote(source)} "
        """'$1 !~ /^#/ && ($2 == target || $1 == source) """
        """{ print $1, $2, $3, $4, $5, $6 }' /etc/fstab"""
    ).splitlines()
    if rows and [row.split() for row in rows] != [fields]:
        raise RuntimeError(f"{path}: conflicting or duplicate fstab entry for {source}")

    files.directory(name=f"Ensure {path} exists", path=path, _sudo=True)

    if not rows:
        entry = " ".join(fields)
        files.line(
            name=f"Add {path} to fstab",
            path="/etc/fstab",
            line=f"^{entry}$",
            replace=entry,
            _sudo=True,
        )
        systemd.daemon_reload(name=f"Reload systemd for {path}", _sudo=True)

    if not related_mounts:
        server.mount(name=f"Mount {path} using fstab", path=path, _sudo=True)

    if "user" in spec:
        files.directory(
            name=f"Set ownership of mounted {path}",
            path=path,
            user=spec["user"],
            group=spec["group"],
            _sudo=True,
        )
