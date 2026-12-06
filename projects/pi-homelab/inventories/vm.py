from pathlib import Path

debian_vm = [
    (
        "lima-pi-homelab",
        {
            "ssh_config_file": str(Path.home() / ".lima/pi-homelab/ssh.config"),
            "filesystems": {
                "/mnt/ssd": {
                    "uuid": "cd184978-5cfd-432f-bd0c-ab6855d99228",
                    "fstype": "ext4",
                    "options": "defaults,noatime,nofail",
                    "dump": 0,
                    "passno": 2,
                },
            },
        },
    ),
]
