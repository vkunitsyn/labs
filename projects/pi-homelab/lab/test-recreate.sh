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
uv run pyinfra inventories/vm.py checks/storage.py --dry

echo '=== Review the second plan (expect no changes) ==='
uv run pyinfra inventories/vm.py deploy.py --dry
