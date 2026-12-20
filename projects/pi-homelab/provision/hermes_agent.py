from pyinfra import host
from pyinfra.facts.files import Directory
from pyinfra.facts.server import Command
from pyinfra.operations import apt, server

home = "/mnt/ssd/hermes"
installed = host.get_fact(Command, command=f"test -x {home}/.local/bin/hermes && echo yes || echo no", _sudo=True)

# Updates are manual. Never run the installer over an existing checkout.
if installed == "no":
    if host.get_fact(Directory, path=f"{home}/.hermes/hermes-agent", _sudo=True) is not None:
        raise RuntimeError("Hermes checkout exists but its launcher is missing. Check the installation.")

    apt.packages(name="Install Hermes prerequisites", packages=["git", "libatomic1"], _sudo=True)
    server.shell(
        name="Install stable Hermes Agent as hermes",
        commands=r"""sudo -Hu hermes bash -ec '
            cd "$HOME"
            installer=$(mktemp)
            trap "rm -f -- \"$installer\"" EXIT
            curl -fsSL https://hermes-agent.nousresearch.com/install.sh -o "$installer"
            bash "$installer" --channel stable --non-interactive --skip-browser --skip-computer-use
            .local/bin/hermes --version
        '""",
        _sudo=True,
    )
