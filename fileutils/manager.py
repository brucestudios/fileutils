"""FileManager class for high-level file operations."""

import os
import shutil
from pathlib import Path
from typing import Union, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class FileManager:
    """High-level file operations with safety checks."""

    def copy(
        self,
        src: Union[str, Path],
        dst: Union[str, Path],
        preserve_metadata: bool = True,
        follow_symlinks: bool = False,
    ) -> bool:
        """
        Copy file or directory.

        Args:
            src: Source path.
            dst: Destination path.
            preserve_metadata: Try to preserve file metadata (timestamps, etc.).
            follow_symlinks: Whether to follow symbolic links.

        Returns:
            True if successful, False otherwise.
        """
        try:
            src_path = Path(src)
            dst_path = Path(dst)

            if not src_path.exists():
                logger.error(f"Source does not exist: {src}")
                return False

            if preserve_metadata:
                # Use copy2 to preserve metadata
                if src_path.is_dir():
                    shutil.copytree(
                        src_path, dst_path, symlinks=not follow_symlinks
                    )
                else:
                    shutil.copy2(src_path, dst_path, follow_symlinks=follow_symlinks)
            else:
                if src_path.is_dir():
                    shutil.copytree(
                        src_path, dst_path, symlinks=not follow_symlinks, copy_function=shutil.copy
                    )
                else:
                    shutil.copy(src_path, dst_path, follow_symlinks=follow_symlinks)
            return True
        except Exception as e:
            logger.error(f"Error copying from {src} to {dst}: {e}")
            return False

    def move(
        self,
        src: Union[str, Path],
        dst: Union[str, Path],
        create_dirs: bool = True,
    ) -> bool:
        """
        Move file or directory.

        Args:
            src: Source path.
            dst: Destination path.
            create_dirs: Create parent directories if they don't exist.

        Returns:
            True if successful, False otherwise.
        """
        try:
            src_path = Path(src)
            dst_path = Path(dst)

            if not src_path.exists():
                logger.error(f"Source does not exist: {src}")
                return False

            if create_dirs:
                dst_path.parent.mkdir(parents=True, exist_ok=True)

            shutil.move(str(src_path), str(dst_path))
            return True
        except Exception as e:
            logger.error(f"Error moving from {src} to {dst}: {e}")
            return False

    def delete(
        self,
        path: Union[str, Path],
        recursive: bool = False,
        force: bool = False,
    ) -> bool:
        """
        Delete file or directory safely.

        Args:
            path: Path to delete.
            recursive: Delete directories recursively.
            force: Ignore errors and continue (if possible).

        Returns:
            True if successful, False otherwise.
        """
        try:
            path_obj = Path(path)
            if not path_obj.exists():
                logger.warning(f"Path does not exist: {path}")
                return True  # Already gone

            if path_obj.is_file() or not recursive:
                path_obj.unlink()
            else:
                shutil.rmtree(path_obj, ignore_errors=force)
            return True
        except Exception as e:
            logger.error(f"Error deleting {path}: {e}")
            if not force:
                return False
            return True  # If force, we consider it success even if there were errors

    def exists(self, path: Union[str, Path]) -> bool:
        """Check if file/directory exists."""
        return Path(path).exists()

    def is_file(self, path: Union[str, Path]) -> bool:
        """Check if path is a file."""
        return Path(path).is_file()

    def is_dir(self, path: Union[str, Path]) -> bool:
        """Check if path is a directory."""
        return Path(path).is_dir()

    def get_size(self, path: Union[str, Path]) -> int:
        """Get file size in bytes."""
        try:
            return Path(path).stat().st_size
        except Exception:
            return 0

    def get_modified_time(self, path: Union[str, Path]) -> float:
        """Get last modification timestamp."""
        try:
            return Path(path).stat().st_mtime
        except Exception:
            return 0.0

    def list_dir(
        self,
        path: Union[str, Path],
        pattern: Optional[str] = None,
        recursive: bool = False,
    ) -> List[Path]:
        """
        List directory contents with optional filtering.

        Args:
            path: Directory to list.
            pattern: Glob pattern to match (e.g., "*.txt").
            recursive: Whether to list recursively.

        Returns:
            List of matching paths.
        """
        try:
            path_obj = Path(path)
            if not path_obj.is_dir():
                logger.warning(f"Not a directory: {path}")
                return []

            if recursive:
                if pattern:
                    return list(path_obj.rglob(pattern))
                else:
                    return list(path_obj.rglob("*"))
            else:
                if pattern:
                    return list(path_obj.glob(pattern))
                else:
                    return list(path_obj.iterdir())
        except Exception as e:
            logger.error(f"Error listing directory {path}: {e}")
            return []

    def find_files(
        self,
        pattern: str,
        root: Union[str, Path] = ".",
        recursive: bool = True,
    ) -> List[Path]:
        """
        Find files matching glob pattern.

        Args:
            pattern: Glob pattern (e.g., "*.py").
            root: Root directory to search.
            recursive: Whether to search recursively.

        Returns:
            List of matching file paths.
        """
        try:
            root_path = Path(root)
            if recursive:
                return list(root_path.rglob(pattern))
            else:
                return list(root_path.glob(pattern))
        except Exception as e:
            logger.error(f"Error finding files with pattern {pattern} in {root}: {e}")
            return []