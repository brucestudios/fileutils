"""Archive handling utilities."""

import tarfile
import zipfile
import gzip
import bz2
import lzma
from pathlib import Path
from typing import Union, List, Optional
import logging
import os

logger = logging.getLogger(__name__)


def create_archive(
    archive_path: Union[str, Path],
    files_or_dirs: Union[List[Union[str, Path]], Union[str, Path]],
    format: str = "zip",
    compression_level: int = 6,
) -> bool:
    """
    Create archive from files or directories.

    Args:
        archive_path: Path to the archive to create.
        files_or_dirs: Single file/dir or list of files/dirs to archive.
        format: Archive format ('zip', 'tar', 'gz', 'bz2', 'xz').
        compression_level: Compression level (0-9).

    Returns:
        True if successful, False otherwise.
    """
    try:
        archive_path = Path(archive_path)
        archive_path.parent.mkdir(parents=True, exist_ok=True)

        # Normalize input to list
        if isinstance(files_or_dirs, (str, Path)):
            files_or_dirs = [files_or_dirs]

        # Convert to Path objects
        paths = [Path(p) for p in files_or_dirs]

        # Validate that all paths exist
        for path in paths:
            if not path.exists():
                logger.error(f"Path does not exist: {path}")
                return False

        # Create archive based on format
        if format == "zip":
            return _create_zip(archive_path, paths, compression_level)
        elif format == "tar":
            return _create_tar(archive_path, paths, compression_level, "tar")
        elif format == "gz":
            return _create_tar(archive_path, paths, compression_level, "gz")
        elif format == "bz2":
            return _create_tar(archive_path, paths, compression_level, "bz2")
        elif format == "xz":
            return _create_tar(archive_path, paths, compression_level, "xz")
        else:
            logger.error(f"Unsupported archive format: {format}")
            return False
    except Exception as e:
        logger.error(f"Error creating archive {archive_path}: {e}")
        return False


def _create_zip(
    archive_path: Path,
    paths: List[Path],
    compression_level: int,
) -> bool:
    """Create ZIP archive."""
    try:
        compression = zipfile.ZIP_DEFLATED
        with zipfile.ZipFile(
            archive_path, "w", compression=compression, compresslevel=compression_level
        ) as zf:
            for path in paths:
                if path.is_file():
                    zf.write(path, path.name)
                else:
                    # Directory: add all files recursively
                    for file_path in path.rglob("*"):
                        if file_path.is_file():
                            # Store with relative path from the directory being archived
                            arcname = file_path.relative_to(path.parent)
                            zf.write(file_path, arcname)
        return True
    except Exception as e:
        logger.error(f"Error creating ZIP archive: {e}")
        return False


def _create_tar(
    archive_path: Path,
    paths: List[Path],
    compression_level: int,
    compression: str,
) -> bool:
    """Create TAR archive with optional compression."""
    try:
        # Determine mode and compression
        if compression == "tar":
            mode = "w"
        elif compression == "gz":
            mode = "w:gz"
        elif compression == "bz2":
            mode = "w:bz2"
        elif compression == "xz":
            mode = "w:xz"
        else:
            raise ValueError(f"Unknown compression type: {compression}")

        with tarfile.open(archive_path, mode) as tf:
            for path in paths:
                if path.is_file():
                    tf.add(path, arcname=path.name)
                else:
                    # Directory: add all files recursively
                    tf.add(path, arcname=path.name)
        return True
    except Exception as e:
        logger.error(f"Error creating TAR archive: {e}")
        return False


def extract_archive(
    archive_path: Union[str, Path],
    extract_dir: Union[str, Path],
    format: Optional[str] = None,
) -> bool:
    """
    Extract archive to directory.

    Args:
        archive_path: Path to the archive.
        extract_dir: Directory to extract to.
        format: Archive format ('zip', 'tar', 'gz', 'bz2', 'xz'). If None, inferred from extension.

    Returns:
        True if successful, False otherwise.
    """
    try:
        archive_path = Path(archive_path)
        extract_dir = Path(extract_dir)

        if not archive_path.is_file():
            logger.error(f"Archive file not found: {archive_path}")
            return False

        # Infer format from extension if not provided
        if format is None:
            suffix = archive_path.suffix.lower()
            if suffix == ".zip":
                format = "zip"
            elif suffix == ".tar":
                format = "tar"
            elif suffix == ".gz":
                format = "gz"
            elif suffix == ".bz2":
                format = "bz2"
            elif suffix == ".xz":
                format = "xz"
            else:
                logger.error(f"Cannot infer archive format from {archive_path}")
                return False

        # Create extract directory
        extract_dir.mkdir(parents=True, exist_ok=True)

        # Extract based on format
        if format == "zip":
            return _extract_zip(archive_path, extract_dir)
        elif format in ["tar", "gz", "bz2", "xz"]:
            return _extract_tar(archive_path, extract_dir, format)
        else:
            logger.error(f"Unsupported archive format: {format}")
            return False
    except Exception as e:
        logger.error(f"Error extracting archive {archive_path}: {e}")
        return False


def _extract_zip(archive_path: Path, extract_dir: Path) -> bool:
    """Extract ZIP archive."""
    try:
        with zipfile.ZipFile(archive_path, "r") as zf:
            zf.extractall(extract_dir)
        return True
    except Exception as e:
        logger.error(f"Error extracting ZIP archive: {e}")
        return False


def _extract_tar(
    archive_path: Path,
    extract_dir: Path,
    compression: str,
) -> bool:
    """Extract TAR archive with optional compression."""
    try:
        # Determine mode
        if compression == "tar":
            mode = "r"
        elif compression == "gz":
            mode = "r:gz"
        elif compression == "bz2":
            mode = "r:bz2"
        elif compression == "xz":
            mode = "r:xz"
        else:
            raise ValueError(f"Unknown compression type: {compression}")

        with tarfile.open(archive_path, mode) as tf:
            tf.extractall(extract_dir)
        return True
    except Exception as e:
        logger.error(f"Error extracting TAR archive: {e}")
        return False


def list_archive_contents(
    archive_path: Union[str, Path],
    format: Optional[str] = None,
) -> List[str]:
    """
    List contents of archive without extracting.

    Args:
        archive_path: Path to the archive.
        format: Archive format ('zip', 'tar', 'gz', 'bz2', 'xz'). If None, inferred from extension.

    Returns:
        List of file/directory names in the archive.
    """
    try:
        archive_path = Path(archive_path)
        if not archive_path.is_file():
            logger.error(f"Archive file not found: {archive_path}")
            return []

        # Infer format from extension if not provided
        if format is None:
            suffix = archive_path.suffix.lower()
            if suffix == ".zip":
                format = "zip"
            elif suffix == ".tar":
                format = "tar"
            elif suffix == ".gz":
                format = "gz"
            elif suffix == ".bz2":
                format = "bz2"
            elif suffix == ".xz":
                format = "xz"
            else:
                logger.error(f"Cannot infer archive format from {archive_path}")
                return []

        # List contents based on format
        if format == "zip":
            return _list_zip_contents(archive_path)
        elif format in ["tar", "gz", "bz2", "xz"]:
            return _list_tar_contents(archive_path, format)
        else:
            logger.error(f"Unsupported archive format: {format}")
            return []
    except Exception as e:
        logger.error(f"Error listing archive contents {archive_path}: {e}")
        return []


def _list_zip_contents(archive_path: Path) -> List[str]:
    """List contents of ZIP archive."""
    try:
        with zipfile.ZipFile(archive_path, "r") as zf:
            return zf.namelist()
    except Exception as e:
        logger.error(f"Error listing ZIP archive contents: {e}")
        return []


def _list_tar_contents(
    archive_path: Path,
    compression: str,
) -> List[str]:
    """List contents of TAR archive with optional compression."""
    try:
        # Determine mode
        if compression == "tar":
            mode = "r"
        elif compression == "gz":
            mode = "r:gz"
        elif compression == "bz2":
            mode = "r:bz2"
        elif compression == "xz":
            mode = "r:xz"
        else:
            raise ValueError(f"Unknown compression type: {compression}")

        with tarfile.open(archive_path, mode) as tf:
            return tf.getnames()
    except Exception as e:
        logger.error(f"Error listing TAR archive contents: {e}")
        return []