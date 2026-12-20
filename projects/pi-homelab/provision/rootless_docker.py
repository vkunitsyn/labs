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
    systemctl = as_hermes + "systemctl --user "
    unit = "/mnt/ssd/hermes/.config/systemd/user/docker.service"
    if host.get_fact(File, path=unit) is None:
        # The installer silently skips unit creation if it cannot reach the user manager.
        yield 'systemctl start "user@$(id -u hermes).service"'
        yield systemctl + "show-environment >/dev/null"
        yield as_hermes + "dockerd-rootless-setuptool.sh install --force"
        yield f'test -s {unit} || {{ echo "Rootless Docker did not create {unit}" >&2; exit 1; }}'

    status = host.get_fact(Command, command=systemctl + "show docker.service -p ActiveState -p UnitFileState")
    if not {"ActiveState=active", "UnitFileState=enabled"}.issubset(status.splitlines()):
        yield systemctl + "daemon-reload"
        yield systemctl + "enable --now docker.service"


rootless_docker(name="Install and enable Rootless Docker for Hermes", _sudo=True)
