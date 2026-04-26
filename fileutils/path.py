"""Path manipulation utilities."""

from pathlib import Path
from typing import Union, List, Optional
import logging
import os

logger = logging.getLogger(__name__)


def normalize_path(path: Union[str, Path]) -> Path:
    """
    Normalize path separators and resolve relative components.

    Args:
        path: Path to normalize.

    Returns:
        Normalized Path object.
    """
    try:
        return Path(path).resolve()
    except Exception as e:
        logger.error(f"Error normalizing path {path}: {e}")
        return Path(path)


def get_filename(path: Union[str, Path], include_extension: bool = True) -> str:
    """
    Get filename from path.

    Args:
        path: Path to the file.
        include_extension: Whether to include the file extension.

    Returns:
        Filename (without directory).
    """
    try:
        p = Path(path)
        if include_extension:
            return p.name
        else:
            return p.stem
    except Exception as e:
        logger.error(f"Error getting filename from {path}: {e}")
        return ""


def get_extension(path: Union[str, Path]) -> str:
    """
    Get file extension.

    Args:
        path: Path to the file.

    Returns:
        File extension including the dot (e.g., '.txt'), or empty string if no extension.
    """
    try:
        return Path(path).suffix
    except Exception as e:
        logger.error(f"Error getting extension from {path}: {e}")
        return ""


def change_extension(path: Union[str, Path], new_extension: str) -> Path:
    """
    Change file extension.

    Args:
        path: Path to the file.
        new_extension: New extension (with or without leading dot).

    Returns:
        New path with changed extension.
    """
    try:
        p = Path(path)
        # Ensure new_extension starts with a dot
        if not new_extension.startswith('.'):
            new_extension = '.' + new_extension
        return p.with_suffix(new_extension)
    except Exception as e:
        logger.error(f"Error changing extension of {path} to {new_extension}: {e}")
        return Path(path)


def ensure_dir(path: Union[str, Path]) -> bool:
    """
    Ensure directory exists, create if needed.

    Args:
        path: Directory path.

    Returns:
        True if directory exists or was created, False otherwise.
    """
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Error ensuring directory {path}: {e}")
        return False


def get_relative_path(path: Union[str, Path], base: Union[str, Path]) -> Optional[Path]:
    """
    Get relative path from base directory.

    Args:
        path: Path to make relative.
        base: Base path.

    Returns:
        Relative path, or None if path is not under base.
    """
    try:
        p = Path(path)
        b = Path(base)
        # Check if path is under base
        try:
            return p.relative_to(b)
        except ValueError:
            # path is not relative to base
            return None
    except Exception as e:
        logger.error(f"Error getting relative path of {path} from {base}: {e}")
        return None


def is_subpath(path: Union[str, Path], parent: Union[str, Path]) -> bool:
    """
    Check if path is within parent directory.

    Args:
        path: Path to check.
        parent: Parent directory path.

    Returns:
        True if path is a subpath of parent, False otherwise.
    """
    try:
        p = Path(path).resolve()
        par = Path(parent).resolve()
        # Check if parent is in path's parents
        return par in p.parents or p == par
    except Exception as e:
        logger.error(f"Error checking if {path} is subpath of {parent}: {e}")
        return False