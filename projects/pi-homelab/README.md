# Pi homelab

A Raspberry Pi 4B with 4 GB of RAM hosts Hermes Agent and provides a separate Docker
daemon for general workloads. The agent can keep working while the laptop is offline.

```mermaid
flowchart TD
    subgraph PI["Raspberry Pi OS · ARM64"]
        SYS["System Docker"]
        subgraph USER["hermes user · 1 GiB memory limit"]
            GW["Hermes Gateway"] --> AG["Hermes Agent"]
            AG -->|Terminal commands| RD["Rootless Docker"]
            RD --> BOX["Sandbox container"]
        end
    end
    SYS -->|/mnt/ssd/docker| SSD["External SSD"]
    RD -->|User container data| SSD
    AG -->|Home directory| SSD
```

Hermes runs on the host. Its terminal sandbox uses the unprivileged Docker daemon,
which keeps its images and volumes separate from system Docker.

The SSD holds application data on `/mnt/ssd` (ext4) and shared files on `/media/data` (exFAT).
The Pi also uses the SSD for zram writeback.

[Deployment guide](DEPLOYMENT.md)
