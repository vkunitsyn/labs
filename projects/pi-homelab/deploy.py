from pyinfra import host, local
from pyinfra.facts.files import FileContents

# Both the user slice and the sandbox rely on cgroup v2 limits.
controllers = host.get_fact(FileContents, path="/sys/fs/cgroup/cgroup.controllers")
available = " ".join(controllers or []).split()
missing = {"cpu", "memory"}.difference(available)
if missing:
    raise RuntimeError(f"Missing cgroup v2 controllers: {', '.join(sorted(missing))}. See DEPLOYMENT.md.")

local.include("provision/storage.py")
local.include("provision/rpi_swap.py")
local.include("provision/docker.py")
local.include("provision/hermes_user.py")
local.include("provision/rootless_docker.py")
local.include("provision/hermes_agent.py")
local.include("provision/hermes_sandbox.py")
local.include("provision/hermes_gateway.py")
