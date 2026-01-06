# pic-mover

Small single-script tool to import photos from a connected camera (PTP) and
organise them by capture date into `yyyy-mm-dd` folders.

This repository now contains a single CLI: [pic_mover.py](pic_mover.py). It
connects to a camera using the `python-gphoto2` bindings (libgphoto2), lists
images on the device, reads each file's capture timestamp exposed by the
camera, and saves files into date-based directories under the destination you
specify.

Key behaviours:
- Connects to the first available PTP camera and prints available storage.
- Uses the camera-reported file mtime as the capture date when available.
- Creates destination folders in `yyyy-mm-dd` format and saves files there.
- Conflict handling via `--on-exists` (choices: `skip`, `overwrite`, `rename`).
- Non-destructive `--dry-run` to preview actions without writing files.

## Requirements

- Python 3.8+
- See [requirements.txt](requirements.txt) for Python packages. It includes:
  - `gphoto2` (python bindings), `tqdm`, and optional imaging libs.
- System dependency: `libgphoto2` (install with Homebrew, apt, etc.).

macOS (Homebrew):

```bash
brew install libgphoto2 pkg-config libusb
```

Debian/Ubuntu:

```bash
sudo apt-get update
sudo apt-get install -y libgphoto2-dev libusb-1.0-0-dev pkg-config
```

Then install Python dependencies inside a venv:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Note: building the `gphoto2` Python package may require a system build toolchain
on your platform.

## Usage

Basic import into a destination directory (connect your camera first):

```bash
.venv/bin/python pic_mover.py /path/to/destination
```

Preview what would happen without writing files:

```bash
.venv/bin/python pic_mover.py --dry-run /path/to/destination
```

Change conflict handling (default is `rename`):

```bash
.venv/bin/python pic_mover.py --on-exists skip /path/to/destination
```



