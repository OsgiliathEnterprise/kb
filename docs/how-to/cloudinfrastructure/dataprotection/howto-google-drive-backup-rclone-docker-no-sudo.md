---
title: Google Drive Backup with rclone in Docker, No sudo Required
diataxis: How-to Guide
domain: cloud-infrastructure
topic: data-protection
source: DEV.to Tech News
source_url: https://dev.to/jamongx/google-drive-backup-with-rclone-in-docker-no-sudo-required-4eh1
date: 2026-12-04
keywords:
- knowledge-base
- data-protection
- cloud-infrastructure
- how-to
---
# Google Drive Backup with rclone in Docker, No sudo Required

## Goal
Send an off-site copy of a nightly encrypted backup folder to Google Drive using rclone **from its official Docker image** — no `sudo` password needed on the server, least-privilege OAuth scope, and a verified restore.

**Result pattern**: after each nightly backup, `rclone sync` makes the Drive folder an exact match for the server's backup folder; rclone can see that one folder and nothing else in the Drive; the database was restored from the Drive copy to prove it works.

## Environment (as used)
- Server: Ubuntu 26.04.1 LTS, Docker 29.1.3, systemd user units (backup timer at 03:00 with `RandomizedDelaySec=15m`), no sudo
- Desktop: Ubuntu with a browser, used **once** to log in to Google; SSH access from desktop to server
- rclone **1.76.0**, pinned image tag `rclone/rclone:1.76.0` (an image update can't change behavior overnight)
- What gets backed up: gpg-encrypted Postgres dump (~34 MB/day), gpg-encrypted Docker Compose config, restic repository of files (~111 MB). The folder holds **only encrypted files** — required because `sync` makes Drive an exact copy, deletions included.

## Two choices to make first (redoing them later is painful)

### 1. Give rclone access to its own files only
By default rclone asks Google for **full Drive access**; the token is saved on the server, so anyone who copies that file can read your whole Drive. The `drive.file` scope limits rclone to "only those files and folders it creates". Downside: rclone can't see anything else — if backups must live inside an existing shared folder created in the web UI, use the `root_folder_id` pinning in Step 4 (rclone finds the folder by ID, not path, so you can drag it anywhere afterwards).

### 2. Use your own OAuth client, not rclone's shared one
Out of the box every rclone user shares one client — and rclone now warns that the shared Google Drive `client_id` **is being retired and will stop working during 2026**. The rclone docs (verified 2026-12-04) say creating your own is "now strongly recommended", and the config prompt itself asks you to "Create your own to avoid interruption". Create the client **before** any folder: with `drive.file`, access is tied to the client that created the files — switching clients halfway through orphans the old folder.

## Setup

### 1. Create your own OAuth client (Google Cloud console → Google Auth Platform)
| Page | What to set | Why |
| --- | --- | --- |
| Branding | App name, support email, **App domain** (home page + privacy policy URLs), Authorized domains | Publish stays gray until the domain fields are filled |
| Audience | External, then **Publish app** (In production) | In "Testing", logins expire after a week — breaks an unattended job |
| Clients | Type **Desktop app** | rclone logs in like a desktop app via a local redirect |
| APIs | Enable **Google Drive API** | rclone calls this API with your client |

No Cloud Storage or billing account needed. A personal app with &lt;100 users can skip Google's verification (you click through an "unverified app" warning at login). Download the client JSON, then load credentials into env vars to keep them off-screen and out of shell history:

```bash
export GDRIVE_CLIENT_ID=$(python3 -c 'import json;print(json.load(open("client.json"))["installed"]["client_id"])')
export GDRIVE_CLIENT_SECRET=$(python3 -c 'import json;print(json.load(open("client.json"))["installed"]["client_secret"])')
```

### 2. Log in on the desktop, copy the config to the server
The server has no browser; the login happens once on the desktop, after which rclone refreshes the token itself. Core of the one-time auth script:

```bash
#!/usr/bin/env bash
set -euo pipefail
REMOTE=${1:?usage: ./gdrive-auth.sh user@server}
IMAGE=rclone/rclone:1.76.0

# Never overwrite a working token on the server
ssh "$REMOTE" 'test ! -e ~/.config/rclone/rclone.conf' \
  || { echo "server already has rclone.conf"; exit 1; }

# Log in into a temp folder that is shredded when the script exits
work=$(mktemp -d)
trap 'find "$work" -type f -exec shred -u {} + 2>/dev/null || true; rm -rf "$work"' EXIT

docker run --rm --network host --user "$(id -u):$(id -g)" -v "$work":/config/rclone "$IMAGE" \
  config create gdrive drive scope=drive.file \
  client_id="$GDRIVE_CLIENT_ID" client_secret="$GDRIVE_CLIENT_SECRET" >/dev/null
grep -q '^token = ' "$work/rclone.conf" || { echo "login did not finish"; exit 1; }

# Copy the config to the server, readable only by your user
ssh "$REMOTE" 'mkdir -p ~/.config/rclone && chmod 700 ~/.config/rclone && umask 077 && cat > ~/.config/rclone/rclone.conf' \
  < "$work/rclone.conf"
```

Less-obvious parts: `--network host` is required because Google redirects the browser back to `127.0.0.1:53682`, where rclone runs a small web server; `>/dev/null` hides stdout (which carries the finished config **including the token** — the login link goes to stderr); `trap … shred` destroys the desktop copy even on failure; `umask 077` makes the server file owner-only from creation.

### 3. Set up rclone on the server
A shell function makes the Docker image behave like an installed `rclone`:

```bash
rclone() {
  docker run --rm --user "$(id -u):$(id -g)" \
    -v ~/.config/rclone:/config/rclone \
    -v /path/to/backups:/src:ro \
    rclone/rclone:1.76.0 "$@"
}
rclone about gdrive:
```

### 4. Create the backup folder and pin rclone to it
```bash
rclone mkdir gdrive:server-backup
rclone lsjson gdrive: --dirs-only    # copy the "ID" of server-backup
rclone config update gdrive root_folder_id=<ID> config_refresh_token=false --non-interactive >/dev/null
```

`root_folder_id` makes this folder the top of the Drive for rclone. Output goes to `/dev/null` because `config update` can print the token. Afterwards you can drag the folder anywhere in Drive — rclone follows by ID.

### 5. Sync to Drive at the end of each backup
The sync script (full `docker run`, since a shell function doesn't exist inside your backup script) ends with:

```bash
docker run --rm --user "$(id -u):$(id -g)" \
  -v "$RCLONE_CONFIG_DIR":/config/rclone \
  -v "$BACKUP_DIR":/src:ro \
  "$RCLONE_IMAGE" sync /src "$DRIVE_REMOTE" --log-level ERROR
```

Then one line at the end of your backup script, after the local backup completes:

```bash
BACKUP_DIR=/path/to/backups ~/bin/drive-sync.sh
```

Reliability design: a failed upload doesn't alert immediately — the local backup is already safe and the next night's sync catches up. The script records each successful sync and exits with an error only after **3 days without one** (`GRACE_DAYS=3`), or right away if it has never succeeded. That error fails the systemd service, so an `OnFailure=` unit can alert (e.g. Telegram). By default rclone moves deleted files to the Drive trash.

### 6. Give the first upload more time
The author's backup unit had `TimeoutStartSec=10min` and the first upload was killed at 317.7 MiB; the rerun finished in 1m37s because rclone skips already-uploaded files. Raised to `TimeoutStartSec=30min`. If your unit sets a start timeout, leave room for the first upload.

## Check it works: restore from Drive
A finished upload doesn't prove you can get data back. Verify contents (not just sizes):

```bash
rclone check /src gdrive: --download
# 0 differences found
# 37 matching files
```

Then do a real restore: download the newest dump, decrypt it, restore into a temporary Postgres container, and compare every table's row count with production (the author's check matched all 57 tables / 18,131 rows across two runs).

## Notes on "no sudo"
The server user must be in the `docker` group to run Docker without sudo — and per Docker's docs, **the docker group grants root-level privileges**. "No sudo" here means no sudo password, not fewer privileges.

Alternatives for browserless login: `rclone authorize` with your own client ID/secret (used by the author), or a Google service account ("unattended mode" in rclone's docs). The official Google Drive app is Windows/macOS only — there is no Linux sync app.

## References
- [Google Drive Backup with rclone in Docker, No sudo Required (DEV.to / jamongx.com)](https://dev.to/jamongx/google-drive-backup-with-rclone-in-docker-no-sudo-required-4eh1)
- [rclone docs: Google Drive backend](https://rclone.org/drive/)
- [rclone docs: Making your own client_id](https://rclone.org/drive/#making-your-own-client-id)
- [rclone docs: Remote setup (machine without a browser)](https://rclone.org/remote_setup/)
- [rclone authorize command reference](https://rclone.org/commands/rclone_authorize/)
