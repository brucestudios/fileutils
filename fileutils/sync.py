"""Folder synchronization utilities."""

import os
import shutil
from pathlib import Path
from typing import Union, Callable, Optional
import logging

logger = logging.getLogger(__name__)


def sync_folders(
    source: Union[str, Path],
    destination: Union[str, Path],
    delete_extraneous: bool = False,
    copy_function: Optional[Callable[[Path, Path], bool]] = None,
) -> bool:
    """
    Synchronize two folders so that destination matches source.

    Args:
        source: Source directory path.
        destination: Destination directory path.
        delete_extraneous: If True, delete files in destination that are not in source.
        copy_function: Function to use for copying individual files. 
                       Should take (src, dst) and return True if successful.
                       If None, uses shutil.copy2.

    Returns:
        True if successful, False otherwise.
    """
    try:
        source_path = Path(source)
        dest_path = Path(destination)

        if not source_path.is_dir():
            logger.error(f"Source is not a directory: {source}")
            return False

        # Create destination if it doesn't exist
        dest_path.mkdir(parents=True, exist_ok=True)

        # Use default copy function if not provided
        if copy_function is None:
            copy_function = lambda src, dst: shutil.copy2(src, dst)

        # Get list of files in source and destination (relative to root)
        source_files = set()
        for root, dirs, files in os.walk(source_path):
            root_path = Path(root)
            for file in files:
                file_path = root_path / file
                rel_path = file_path.relative_to(source_path)
                source_files.add(rel_path)

        dest_files = set()
        for root, dirs, files in os.walk(dest_path):
            root_path = Path(root)
            for file in files:
                file_path = root_path / file
                rel_path = file_path.relative_to(dest_path)
                dest_files.add(rel_path)

        # Files to copy (exist in source but not in destination, or newer in source)
        files_to_copy = []
        for rel_path in source_files:
            src_file = source_path / rel_path
            dest_file = dest_path / rel_path
            if not dest_file.exists():
                files_to_copy.append((src_file, dest_file))
            else:
                # Compare modification times
                if src_file.stat().st_mtime > dest_file.stat().st_mtime:
                    files_to_copy.append((src_file, dest_file))

        # Copy files
        for src_file, dest_file in files_to_copy:
            # Ensure destination directory exists
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            if not copy_function(src_file, dest_file):
                logger.error(f"Failed to copy {src_file} to {dest_file}")
                return False

        # Delete extraneous files if requested
        if delete_extraneous:
            for rel_path in dest_files - source_files:
                dest_file = dest_path / rel_path
                try:
                    if dest_file.is_file():
                        dest_file.unlink()
                    else:
                        shutil.rmtree(dest_file)
                except Exception as e:
                    logger.error(f"Error deleting {dest_file}: {e}")
                    return False

        return True
    except Exception as e:
        logger.error(f"Error synchronizing folders {source} and {destination}: {e}")
        return False