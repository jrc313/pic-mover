#!/usr/bin/env python3

import argparse
import os
from datetime import datetime
from pathlib import Path
import locale
import logging
import sys
from tqdm import tqdm

try:
    import gphoto2 as gp
except Exception:
    print('python-gphoto2 bindings not available. Install via your package manager or pip.')
    print('pip3 install gphoto2 --user --only-binary :all:')
    sys.exit(2)

def sizeof_fmt(num, suffix="B"):
    for unit in ("Ki", "Mi", "Gi", "Ti", "Pi", "Ei", "Zi"):
        if abs(num) < 1024.0:
            return f"{num:3.1f}{unit}{suffix}"
        num /= 1024.0
    return f"{num:.1f}Yi{suffix}"

def try_get_config_item(camera, item, default = "None"):
    try:
        config_item = camera.get_single_config(item)
        return config_item.get_value()
    except:
        return default

def get_file_date(camera, path, filename):
    info = camera.file_get_info(path, filename)
    return datetime.fromtimestamp(info.file.mtime).strftime('%Y-%m-%d')
    
def list_files(camera, path = '/'):
    files = []
    # Get files in current path
    filenames = camera.folder_list_files(path)
    for filename in filenames.keys():
        files.append(os.path.join(path, filename))
    # Recurse through folders in current path
    folders = camera.folder_list_folders(path)
    for folder in folders.keys():
        files.extend(list_files(camera, os.path.join(path, folder)))
    return files

def organise_images(camera, dest_dir, conflict_action = 'rename', dry_run=False):
    files = list_files(camera)
    if not files:
        print("No images on the camera")
        return
    
    print(f"Found {len(files)} image files")
    print()
    
    for file in tqdm(files, desc="Processing images", unit="file"):
        path, filename = os.path.split(file)
        image_date = get_file_date(camera, path, filename)
        dest_dir_with_date = os.path.join(dest_dir, image_date)
        
        if not dry_run:
            if not os.path.isdir(dest_dir_with_date):
                os.makedirs(dest_dir_with_date)

        dest = os.path.join(dest_dir_with_date, filename)

        if Path(dest).exists():
            if conflict_action == 'skip':
                tqdm.write(f'Skipped {filename} (already exists)')
                continue
            elif conflict_action == 'rename':
                counter = 1
                filename_p = Path(filename)
                while Path(dest).exists():
                    dest = os.path.join(dest_dir_with_date, filename_p.stem + f'_{counter}' + filename_p.suffix)
                    counter += 1
                new_dest, new_filename = os.path.split(dest)
                tqdm.write(f"{filename} already exists - renamed to {new_filename}")
                
        if dry_run:
            tqdm.write(f'Would copy {filename} to {dest}')
        else:
            camera_file = camera.file_get(path, filename, gp.GP_FILE_TYPE_NORMAL)
            camera_file.save(dest)
    

def connect_camera():
    camera = gp.Camera()
    
    if not camera:
        print("No camera found")
        return None
    
    camera.init()

    manufacturer = try_get_config_item(camera, "manufacturer", "Unknown manufacturer")
    model = try_get_config_item(camera, "cameramodel", "Unknown model")
    
    print(f"Connected to {manufacturer} {model}")
    print()
    
    print("Available storage:")
    for storage in camera.get_storageinfo():
        capacity = sizeof_fmt(storage.capacitykbytes)
        free = sizeof_fmt(storage.freekbytes)
        print(f'{storage.description}: {free} / {capacity}')

    print()
    return camera

def main():
    parser = argparse.ArgumentParser(description='Organise images into date-based directories.')
    parser.add_argument('dest_dir', help='Destination directory for organized images')
    parser.add_argument('--on-exists',
        choices=['skip', 'overwrite', 'rename'],
        default='rename',
        help='How to handle existing files: skip (leave existing file), overwrite (replace existing file), or rename (add number suffix)')
    parser.add_argument('--dry-run', action='store_true', help='Show actions without writing files')
    args = parser.parse_args()
    
    print(f'Copying to {args.dest_dir}')
    print(f'File conflict handling: {args.on_exists}')
    print()
        
    locale.setlocale(locale.LC_ALL, '')
    logging.basicConfig(
        format='%(levelname)s: %(name)s: %(message)s', level=logging.WARNING)
    gp.check_result(gp.use_python_logging())
    
    camera = None
    
    try:
        camera = connect_camera()
        organise_images(camera, args.dest_dir, args.on_exists, args.dry_run)
        
        
    except Exception as e:
        logging.error(e)
        
    finally:
        if camera:
            camera.exit()


if __name__ == '__main__':
    main()