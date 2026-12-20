from pyinfra import host
from pyinfra.api import operation
from pyinfra.facts.files import File
from pyinfra.facts.server import Command


@operation()
def rootless_docker():
    # Resolve the UID on the target after the account has been created.
    as_hermes = (
        "runtime=/run/user/$(id -u hermes) && "
        'sudo -H -u hermes env XDG_RUNTIME_DIR="$runtime" '
        'DBUS_SESSION_BUS_ADDRESS="unix:path=$runtime/bus" '
    )
    unit = "/mnt/ssd/hermes/.config/systemd/user/docker.service"
    if host.get_fact(File, path=unit) is None:
        yield as_hermes + "dockerd-rootless-setuptool.sh install --force"

    systemctl = as_hermes + "systemctl --user "
    status = host.get_fact(Command, command=systemctl + "show docker.service -p ActiveState -p UnitFileState")
    if not {"ActiveState=active", "UnitFileState=enabled"}.issubset(status.splitlines()):
        yield systemctl + "enable --now docker.service"


rootless_docker(name="Install and enable Rootless Docker for Hermes", _sudo=True)
