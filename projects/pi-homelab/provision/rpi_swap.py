from io import StringIO

from pyinfra import host
from pyinfra.operations import apt, files

if "raspberry_pi" in host.groups:
    apt.packages(
        name="Ensure rpi-swap is installed",
        packages=["rpi-swap"],
        _sudo=True,
    )

    files.directory(
        name="Ensure the rpi-swap drop-in directory exists",
        path="/etc/rpi/swap.conf.d",
        _sudo=True,
    )

    files.put(
        name="Configure the rpi-swap writeback file on SSD",
        src=StringIO("[File]\nPath=/mnt/ssd/swap\n"),
        dest="/etc/rpi/swap.conf.d/85-swap-ssd.conf",
        _sudo=True,
    )
