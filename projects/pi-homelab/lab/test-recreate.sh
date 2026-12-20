#!/bin/sh
set -eu
cd "$(dirname "$0")/.."

if [ "${1:-}" != "--destroy-test-vm" ]; then
    echo 'Usage: lab/test-recreate.sh --destroy-test-vm' >&2
    exit 2
fi

echo '=== Remove the test instance and its data disk ==='
./lab/vm.sh destroy

instances=$(limactl list --format '{{.Name}}')
disks=$(limactl disk list)
if printf '%s\n' "$instances" | grep -Fxq pi-homelab; then
    echo 'FAIL: the test instance still exists.' >&2
    exit 1
fi
if printf '%s\n' "$disks" | awk '{print $1}' | grep -Fxq pi-homelab-data; then
    echo 'FAIL: the test data disk still exists.' >&2
    exit 1
fi
echo 'OK: both test resources were removed.'

echo '=== Recreate the lab from the repository ==='
./lab/vm.sh create

echo '=== Apply the deploy to the new instance ==='
uv run pyinfra inventories/vm.py deploy.py --yes
echo '=== Verify the guest after a restart ==='
limactl restart --tty=false pi-homelab
uv run pyinfra inventories/vm.py checks/storage.py --dry
limactl shell --workdir=/ pi-homelab sh -eu -s <<'GUEST'
systemctl is-active docker.service
systemctl is-active containerd.service
runtime=/run/user/$(id -u hermes)
sudo -Hu hermes env XDG_RUNTIME_DIR="$runtime" DBUS_SESSION_BUS_ADDRESS="unix:path=$runtime/bus" \
    DOCKER_HOST="unix://$runtime/docker.sock" sh -eu -c '
    cd "$HOME"
    systemctl --user is-active docker.service
    docker info --format "{{json .SecurityOptions}}" | grep -F "name=rootless"
    test "$(docker info --format "{{.DockerRootDir}}")" = "$HOME/.local/share/docker"
    .local/bin/hermes --version
    test "$(.local/bin/hermes config get terminal.backend)" = docker
    gateway=hermes-gateway.service
    test "$(systemctl --user show "$gateway" -p UnitFileState --value)" = disabled
    test "$(systemctl --user show "$gateway" -p ActiveState --value)" = inactive
'
GUEST

echo '=== Repeat the deploy and fail on changes ==='
result=$(uv run pyinfra inventories/vm.py deploy.py --yes --json)
printf '%s\n' "$result" | uv run python -c '
import json, sys
result = json.load(sys.stdin)["results"]
for op in result["operations"]:
    if op["success"] or op["error"]:
        print(op["name"], "changed:", op["success"], "failed:", op["error"])
totals = result["totals"]
if result["failed_hosts"] or not totals["no_change"] or totals["no_change"] != totals["hosts"]:
    sys.exit(f"FAIL: {totals}")
print("PASS: reboot checks passed, unchanged operations:", totals["no_change"])
'
