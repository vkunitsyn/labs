raspberry_pi = [
    (
        "pi",
        {
            "filesystems": {
                "/mnt/ssd": {
                    "uuid": "245e9144-8816-4c2d-ab96-622eb35840ce",
                    "fstype": "ext4",
                    "user": "pi",
                    "group": "pi",
                    "options": "defaults,noatime,nofail",
                    "dump": 0,
                    "passno": 2,
                },
                "/media/data": {
                    "uuid": "7619-0320",
                    "fstype": "exfat",
                    "options": "uid=1000,gid=1000,umask=022,nofail",
                    "dump": 0,
                    "passno": 0,
                },
            },
        },
    ),
]
