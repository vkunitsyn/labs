from io import StringIO

from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Command
from pyinfra.operations import apt, files, server

apt.packages(name="Install user D-Bus and UID mapping tools", packages=["dbus-user-session", "uidmap"], _sudo=True)


@operation()
def hermes_user():
    yield from server.group._inner(group="hermes")
    yield from server.user._inner(
        user="hermes", group="hermes", home="/mnt/ssd/hermes", shell="/bin/bash", create_home=True
    )

    # Debian assigns the UID when useradd runs.
    uid = int(host.get_fact(Command, command="id -u hermes"))
    drop_ins = {
        f"user@{uid}.service.d/50-ssd.conf": "[Unit]\nRequiresMountsFor=/mnt/ssd\n",
        f"user-{uid}.slice.d/50-memory.conf": "[Slice]\nMemoryMax=1G\n",
    }
    changed = False
    for path, content in drop_ins.items():
        for command in files.put._inner(
            src=StringIO(content), dest=f"/etc/systemd/system/{path}", mode="644", user="root", group="root"
        ):
            changed = True
            yield command
    if changed:
        yield "systemctl daemon-reload"
    if host.get_fact(File, path="/var/lib/systemd/linger/hermes") is None:
        yield "loginctl enable-linger hermes"


hermes_user(name="Configure Hermes account, SSD dependency, memory limit and linger", _sudo=True)
