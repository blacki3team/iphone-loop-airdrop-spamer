# Running Taha2Dev AirDropLab in iSH

iSH is a Linux (Alpine) userspace on iPhone. This lab is written for that environment: terminal only, Python 3, no pip packages.

## Copy the project onto the phone

**Option A — Files app**

1. Put the project folder in iCloud Drive or On My iPhone.
2. In iSH: `apk add python3` if needed.
3. iSH mounts the Files app at `/mnt/` or via the iSH Files bookmark. Copy or `cd` into the folder.

**Option B — git (if you added git)**

```sh
apk update
apk add git python3
git clone <your-repo-url>
cd phone-air-droop
./install.sh
```

## Install

```sh
chmod +x install.sh airdroplab
./install.sh
```

If `/usr/local/bin` is not on `PATH`, the installer also creates `~/bin/airdroplab`. Add it once:

```sh
export PATH="$HOME/bin:$PATH"
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.profile
```

## Touch-friendly input

iSH is line-oriented. After each choice, tap **Enter**.

| Key | Action |
| --- | --- |
| `1`–`9` | Menu item |
| `A` | Accept incoming (simulated) |
| `R` | Reject incoming (simulated) |
| `P` | Pause between attempts |
| `C` | Continue |
| `X` | Stop |
| `Q` | Quit dashboard |

Increase iSH font size in the iSH settings if buttons feel small.

## Performance

iSH emulates x86. The lab is light (no animation storms). If the screen flickers, the dashboard redraws at most once per second during waits.

## Python

```sh
python3 --version
```

Alpine 3.x ships Python 3.9+. The code avoids the walrus operator in a few spots but is written for **3.8+**.
