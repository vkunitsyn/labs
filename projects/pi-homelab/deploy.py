from pyinfra import local

local.include("provision/storage.py")
local.include("provision/rpi_swap.py")
local.include("provision/docker.py")
local.include("provision/hermes_user.py")
local.include("provision/rootless_docker.py")
local.include("provision/hermes_agent.py")
local.include("provision/hermes_gateway.py")
