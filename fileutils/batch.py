"""Batch processing utilities."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable, List, Tuple, Any, Optional
import logging

logger = logging.getLogger(__name__)


class FileFilter:
    """Filter for selecting files based on various criteria."""

    def __init__(
        self,
        extensions: Optional[List[str]] = None,
        exclude_extensions: Optional[List[str]] = None,
        min_size: Optional[int] = None,
        max_size: Optional[int] = None,
        contains: Optional[str] = None,
        excludes: Optional[str] = None,
    ):
        """
        Initialize file filter.

        Args:
            extensions: List of file extensions to include (e.g., ['.txt', '.py']).
            exclude_extensions: List of file extensions to exclude.
            min_size: Minimum file size in bytes.
            max_size: Maximum file size in bytes.
            contains: String that must be present in the file path.
            excludes: String that must not be present in the file path.
        """
        self.extensions = set(ext.lower() for ext in extensions) if extensions else None
        self.exclude_extensions = set(ext.lower() for ext in exclude_extensions) if exclude_extensions else None
        self.min_size = min_size
        self.max_size = max_size
        self.contains = contains
        self.excludes = excludes

    def __call__(self, filepath: Path) -> bool:
        """
        Check if a file matches the filter criteria.

        Args:
            filepath: Path to the file.

        Returns:
            True if the file matches all criteria, False otherwise.
        """
        try:
            # Check extension
            if self.extensions is not None:
                if filepath.suffix.lower() not in self.extensions:
                    return False
            if self.exclude_extensions is not None:
                if filepath.suffix.lower() in self.exclude_extensions:
                    return False

            # Check size
            size = filepath.stat().st_size
            if self.min_size is not None and size < self.min_size:
                return False
            if self.max_size is not None and size > self.max_size:
                return False

            # Check string contains/excludes
            path_str = str(filepath)
            if self.contains is not None and self.contains not in path_str:
                return False
            if self.excludes is not None and self.excludes in path_str:
                return False

            return True
        except Exception as e:
            logger.debug(f"Error checking file {filepath}: {e}")
            return False


def batch_process(
    root: Union[str, Path],
    func: Callable[[Path], Any],
    filter: Optional[FileFilter] = None,
    recursive: bool = False,
    max_workers: Optional[int] = None,
) -> List[Tuple[Path, Any]]:
    """
    Process multiple files with a function, optionally in parallel.

    Args:
        root: Root directory to search for files.
        func: Function to apply to each file. Takes a Path and returns any value.
        filter: FileFilter instance to select files. If None, all files are processed.
        recursive: Whether to search recursively.
        max_workers: Maximum number of worker threads. If None, uses default (number of CPUs * 5).

    Returns:
        List of tuples (filepath, result) for each processed file.
    """
    root_path = Path(root)
    if not root_path.is_dir():
        logger.error(f"Root path is not a directory: {root}")
        return []

    # Gather files
    if recursive:
        files = list(root_path.rglob("*"))
    else:
        files = list(root_path.glob("*"))

    # Filter to only files (not directories)
    files = [f for f in files if f.is_file()]

    # Apply filter
    if filter is not None:
        files = [f for f in files if filter(f)]

    logger.info(f"Found {len(files)} files to process")

    # Process files
    results = []
    if max_workers is None or max_workers == 1:
        # Sequential processing
        for filepath in files:
            try:
                result = func(filepath)
                results.append((filepath, result))
            except Exception as e:
                logger.error(f"Error processing {filepath}: {e}")
                results.append((filepath, None))
    else:
        # Parallel processing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_file = {executor.submit(func, filepath): filepath for filepath in files}
            for future in as_completed(future_to_file):
                filepath = future_to_file[future]
                try:
                    result = future.result()
                    results.append((filepath, result))
                except Exception as e:
                    logger.error(f"Error processing {filepath}: {e}")
                    results.append((filepath, None))

    return results