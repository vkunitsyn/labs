import json
import tomllib
from io import StringIO

from pyinfra import host
from pyinfra.facts.deb import DebPackages
from pyinfra.facts.files import FileContents
from pyinfra.operations import apt, files, systemd
from pyinfra.operations.util import any_changed

packages = [
    "containerd.io",
    "docker-ce",
    "docker-ce-cli",
    "docker-buildx-plugin",
    "docker-compose-plugin",
    "docker-ce-rootless-extras",
]
installed = host.get_fact(DebPackages)
docker_config = {
    "data-root": "/mnt/ssd/docker",
    "log-driver": "json-file",
    "log-opts": {"max-size": "10m", "max-file": "3"},
}
containerd_config = 'version = 2\nroot = "/mnt/ssd/containerd"\n'

# Keep working configurations, including local additions and formatting.
# Moving an existing daemon's store requires a separate data migration.
for path, package, contents, parse in (
    ("/etc/docker/daemon.json", "docker-ce", json.dumps(docker_config, indent=2) + "\n", json.loads),
    ("/etc/containerd/config.toml", "containerd.io", containerd_config, tomllib.loads),
):
    current = host.get_fact(FileContents, path=path, _sudo=True)
    if current is None:
        if package in installed:
            raise RuntimeError(f"{package} is installed without {path}; review its existing store")
        files.put(
            name=f"Configure {path} before package installation",
            src=StringIO(contents),
            dest=path,
            create_remote_dir=True,
            user="root",
            group="root",
            mode="644",
            _sudo=True,
        )
    else:
        actual = parse("\n".join(current))
        if any(actual.get(key) != value for key, value in parse(contents).items()):
            raise RuntimeError(f"Existing settings in {path} differ; review before changing them")

drop_ins = []
for service in ("containerd", "docker"):
    drop_ins.append(
        files.put(
            name=f"Require SSD for {service}",
            src=StringIO("[Unit]\nRequiresMountsFor=/mnt/ssd\n"),
            dest=f"/etc/systemd/system/{service}.service.d/ssd.conf",
            create_remote_dir=True,
            user="root",
            group="root",
            mode="644",
            _sudo=True,
        )
    )
systemd.daemon_reload(name="Load SSD dependencies", _if=any_changed(*drop_ins), _sudo=True)

apt.packages(name="Install HTTPS download prerequisites", packages=["ca-certificates", "curl"], _sudo=True)
files.directory(name="Ensure APT keyring directory exists", path="/etc/apt/keyrings", _sudo=True)
key = files.download(
    name="Install the Docker signing key",
    src="https://download.docker.com/linux/debian/gpg",
    dest="/etc/apt/keyrings/docker.asc",
    mode="644",
    _sudo=True,
)
source = files.put(
    name="Configure Docker stable for Debian trixie arm64",
    src=StringIO(
        "Types: deb\nURIs: https://download.docker.com/linux/debian\n"
        "Suites: trixie\nComponents: stable\nArchitectures: arm64\n"
        "Signed-By: /etc/apt/keyrings/docker.asc\n"
    ),
    dest="/etc/apt/sources.list.d/docker.sources",
    mode="644",
    _sudo=True,
)
missing = any(package not in installed for package in packages)
apt.update(
    name="Refresh APT indexes for Docker",
    _if=lambda: missing or key.did_change() or source.did_change(),
    _sudo=True,
)
apt.packages(
    name="Install Docker Engine and plugins",
    packages=packages,
    extra_install_args="-o Dpkg::Options::=--force-confold",
    _sudo=True,
)
for service in ("containerd", "docker"):
    systemd.service(name=f"Enable and start {service}", service=service, enabled=True, _sudo=True)
