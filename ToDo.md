## ToDo List

LeapTime Manager aims to bring Timeshift’s system backup and restore, Mint Backup Tool’s APT and tarball workflows, luckyBackup’s rsync synchronization, and Syncthing’s local-network backup and sync use case into one tool for Debian and Ubuntu. System backups will use rsync and support local drives, LAN computers over SSH, and mounted network drives. For SFTP destinations, rsync will write to a locally mounted path.

Each numbered row is one feature. Implement its backend and headless CLI first, then implement its GUI frontend using the same backend. Keep both commits together in that order before starting the next feature. CLI commands support noninteractive use and signal failures through exit status.

Use `leaptime-manager <feature> <operation> [options]` for new commands.

| Feature | Operations |
|---|---|
| `apt` | `backup`, `restore`, `schedule` |
| `data` | `backup`, `restore`, `sync` |
| `system` | `backup`, `restore` |

### APT backup and restore

- [x] Export an APT package list from the GUI.
- [x] Restore selected APT packages from a list in the GUI.

| # | Done | Feature | What it delivers |
|---:|:---:|---|---|
| 1 | [x] | Add APT backup CLI | Export the installed package list from a headless system using the existing backup workflow. |
| 2 | [x] | Add APT restore CLI | Restore selected packages from a saved list, with an option for unattended confirmation. |
| 3 | [x] | Schedule APT backups | Create, change, and disable recurring exports. Run with the GUI closed and report the last result and next run. |

### User data backup and restore

| # | Done | Feature | What it delivers |
|---:|:---:|---|---|
| 4 | [ ] | Add one-off tarball backup CLI | Expose the existing archive creation workflow with source, destination, compression, and exclusion options. |
| 5 | [ ] | Complete one-off rsync backup | Copy selected files and folders locally through the GUI or CLI. Record success only when rsync succeeds. |
| 6 | [ ] | Restore data from a tar archive | Restore a saved archive to a chosen directory with an explicit overwrite policy. |
| 7 | [ ] | Restore data from an rsync copy | Restore a saved rsync copy to a chosen directory with the same conflict handling. |

### Backup management

| # | Done | Feature | What it delivers |
|---:|:---:|---|---|
| 8 | [ ] | Add backup inventory CLI | List registered backups and show their details and locations. |
| 9 | [ ] | Add backup removal CLI | Remove registered backups with the same confirmation and deletion behavior as the GUI. |

### Data synchronization and version history

| # | Done | Feature | What it delivers |
|---:|:---:|---|---|
| 10 | [ ] | Add compressed Sync | Keep one current archive of selected files and folders. Replace it only after a successful run. |
| 11 | [ ] | Add rsync Sync | Keep one current mirror in a dedicated destination. Explain how source deletions affect the mirror. |
| 12 | [ ] | Schedule Sync jobs | Run either Sync method at a user-defined interval and report job status. |
| 13 | [ ] | Add compressed incremental backups | Store changes in compressed increments and restore a selected point in time. |
| 14 | [ ] | Add rsync incremental backups | Create dated, browsable restore points that reuse unchanged files and allow recovery from a selected version. |
| 15 | [ ] | Schedule incremental backups | Run either incremental method at a user-defined interval and report job status. |

### System backups and network destinations

| # | Done | Feature | What it delivers |
|---:|:---:|---|---|
| 16 | [ ] | Add local rsync system snapshots | Back up the system to a local drive, preserving restore metadata and excluding runtime filesystems and the backup destination. |
| 17 | [ ] | Restore a system snapshot | Restore a selected snapshot from a recovery environment, with target review and explicit confirmation. |
| 18 | [ ] | Support mounted network drives | Use mounted LAN drives for rsync jobs and fail the job if the selected mount is unavailable. |
| 19 | [ ] | Support rsync over SSH | Back up, sync, and restore directly against an rsync-capable computer on the local network. |
| 20 | [ ] | Support mounted SFTP destinations | Use rsync against a locally mounted SFTP path for backup, sync, and restore. Check that the mount is available before running. |
| 21 | [ ] | Schedule system snapshots | Run system backups at a user-defined interval using the same job controls as scheduled data backups. |

