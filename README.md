# pic-mover

A small Python utility to organise photos by capture date.

## What it does

- Recursively scans a source directory (including nested folders) for images.
- Extracts capture date from EXIF metadata (DateTimeOriginal). If EXIF is missing, falls back to the file modification time.
- Creates date-based subdirectories in the format `yyyy-mm-dd` under the destination directory and copies images there.
- Provides conflict handling modes: `skip`, `overwrite`, or `rename` (default).
- Shows a progress bar while processing (requires `tqdm`).

## Requirements

- Python 3.8+ (the project was developed in a venv in this repo)
- Packages: Pillow, exifread, tqdm

## Install (recommended in a virtualenv)

### create & activate a venv (macOS/Linux)
python3 -m venv .venv
source .venv/bin/activate

### install dependencies
pip install Pillow exifread tqdm


## Usage

Run the script with the source directory (where your SD card or photos are) and the destination directory (where organised photos will go):

```bash
# using the venv python (recommended)
.venv/bin/python pic_mover.py /path/to/source /path/to/destination

# With conflict handling option (choices: skip, overwrite, rename)
.venv/bin/python pic_mover.py --on-exists skip /path/to/source /path/to/destination
```

## Options
- --on-exists: How to handle files that already exist at the destination. Options:
  - skip: do not copy the file and leave the existing file in place
  - overwrite: replace the existing file with the new one
  - rename: add a numeric suffix to the filename to avoid clobbering (default)

