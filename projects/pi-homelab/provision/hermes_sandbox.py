from shlex import quote

from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.facts.server import Command
from pyinfra.operations import server

home = "/mnt/ssd/hermes"
cli = f"cd {home} && sudo -Hu hermes .local/bin/hermes config"
settings = {
    "docker_image": "nikolaik/python-nodejs:python3.15-nodejs26",
    "container_cpu": "1",
    "container_memory": "384",
    "container_persistent": "true",
    "docker_network": "true",
    "docker_mount_cwd_to_workspace": "false",
    "backend": "docker",
}

# The installer has not run yet when pyinfra prepares a clean host.
configured = host.get_fact(File, path=f"{home}/.hermes/config.yaml", _sudo=True)
for key, value in settings.items():
    if configured:
        current = host.get_fact(Command, command=f"{cli} get terminal.{key}", _sudo=True)
        if current == value:
            continue
    server.shell(
        name=f"Set terminal.{key} to {value}",
        commands=f"{cli} set terminal.{key} {quote(value)}",
        _sudo=True,
    )
