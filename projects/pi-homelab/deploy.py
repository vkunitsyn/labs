from pyinfra import local

local.include("provision/storage.py")
local.include("provision/rpi_swap.py")
local.include("provision/docker.py")
