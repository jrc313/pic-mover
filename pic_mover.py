#!/usr/bin/env python3

import os
import shutil
from datetime import datetime
from pathlib import Path
import exifread
from PIL import Image
import argparse
from tqdm import tqdm

def get_image_date(file_path):
    """Extract the capture date from image metadata."""
    # Try to get date from EXIF data first (for both JPEG and DNG)
    try:
        with open(file_path, 'rb') as f:
            tags = exifread.process_file(f, stop_tag='EXIF DateTimeOriginal')
            if 'EXIF DateTimeOriginal' in tags:
                date_str = str(tags['EXIF DateTimeOriginal'])
                return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
    except:
        pass

    # Fallback to PIL for JPEG files
    try:
        with Image.open(file_path) as img:
            exif = img._getexif()
            if exif:
                # 36867 corresponds to DateTimeOriginal in EXIF
                if 36867 in exif:
                    date_str = exif[36867]
                    return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
    except:
        pass

    # If no date found in metadata, use file modification time
    return datetime.fromtimestamp(os.path.getmtime(file_path))

def organize_images(source_dir, dest_dir, conflict_action='rename'):
    """
    Organize images from source directory into date-based subdirectories in destination directory.
    
    Args:
        source_dir: Source directory containing images
        dest_dir: Destination directory for organized images
        conflict_action: How to handle existing files ('skip', 'overwrite', or 'rename')
    """
    source_path = Path(source_dir)
    dest_path = Path(dest_dir)

    # Create destination directory if it doesn't exist
    dest_path.mkdir(parents=True, exist_ok=True)

    # Supported file extensions
    extensions = {'.dng'}

    # Get list of image files first
    image_files = [f for f in source_path.rglob('*') if f.suffix.lower() in extensions]
    
    if not image_files:
        print("No image files found in the source directory")
        return

    print(f"Found {len(image_files)} image files")
    
    # Process each file with progress bar
    for file_path in tqdm(image_files, desc="Processing images", unit="file"):
            try:
                # Get image capture date
                capture_date = get_image_date(str(file_path))
                
                # Create directory name in yyyy-mm-dd format
                date_dir = capture_date.strftime('%Y-%m-%d')
                new_dir = dest_path / date_dir
                
                # Create the date directory if it doesn't exist
                new_dir.mkdir(exist_ok=True)
                
                # Generate destination file path
                dest_file = new_dir / file_path.name
                
                # Handle existing files according to conflict_action
                if dest_file.exists():
                    if conflict_action == 'skip':
                        tqdm.write(f'Skipped {file_path.relative_to(source_path)} (already exists)')
                        continue
                    elif conflict_action == 'rename':
                        # Handle duplicate filenames by adding a number
                        counter = 1
                        while dest_file.exists():
                            name = file_path.stem + f'_{counter}' + file_path.suffix
                            dest_file = new_dir / name
                            counter += 1
                    # For 'overwrite', we'll use the original path and let copy2 overwrite
                
                # Copy the file
                shutil.copy2(str(file_path), str(dest_file))
                tqdm.write(f'Copied {file_path.relative_to(source_path)} to {date_dir}')
                
            except Exception as e:
                tqdm.write(f'Error processing {file_path.relative_to(source_path)}: {str(e)}')

def main():
    parser = argparse.ArgumentParser(description='Organize images into date-based directories.')
    parser.add_argument('source_dir', help='Source directory containing images')
    parser.add_argument('dest_dir', help='Destination directory for organized images')
    parser.add_argument(
        '--on-exists',
        choices=['skip', 'overwrite', 'rename'],
        default='rename',
        help='How to handle existing files: skip (leave existing file), overwrite (replace existing file), or rename (add number suffix)'
    )
    
    args = parser.parse_args()
    
    print(f'Processing images from {args.source_dir}')
    print(f'Copying to {args.dest_dir}')
    print(f'File conflict handling: {args.on_exists}')
    
    organize_images(args.source_dir, args.dest_dir, args.on_exists)
    print('Done!')

if __name__ == '__main__':
    main()