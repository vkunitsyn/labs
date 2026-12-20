from shlex import quote

from pyinfra import host
from pyinfra.facts.files import File, FileContents
from pyinfra.operations import server

unit = "/mnt/ssd/hermes/.config/systemd/user/hermes-gateway.service"
drop_in = f"{unit}.d/50-docker.conf"
config = """[Unit]
Wants=docker.service
After=docker.service

[Service]
Environment="DOCKER_HOST=unix://%t/docker.sock"
"""

commands = []
if host.get_fact(File, path=unit, _sudo=True) is None:
    # Activation waits for the agent configuration and credentials.
    commands.append(".local/bin/hermes gateway install --if-missing --no-start-now --no-start-on-login")
    commands.append(f"test -f {unit}")

current = host.get_fact(FileContents, path=drop_in, _sudo=True)
if current is None:
    commands.extend([f"mkdir -p {unit}.d", f"printf %s {quote(config)} > {drop_in}"])
elif current != config.splitlines():
    raise RuntimeError(f"Review the existing Docker settings in {drop_in} before changing them")

if commands:
    commands.insert(0, 'cd "$HOME"')
    commands.append("systemctl --user daemon-reload")
    server.shell(
        name="Install Hermes Gateway and connect it to rootless Docker",
        commands=(
            "runtime=/run/user/$(id -u hermes) && "
            'sudo -Hu hermes env XDG_RUNTIME_DIR="$runtime" DBUS_SESSION_BUS_ADDRESS="unix:path=$runtime/bus" '
            "bash -ec " + quote("\n".join(commands))
        ),
        _sudo=True,
    )
