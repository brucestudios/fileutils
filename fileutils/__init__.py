"""FileUtils - Comprehensive file operations library."""

from .core import (
    read_file,
    write_file,
    read_json,
    write_json,
    read_csv,
    write_csv,
    read_yaml,
    write_yaml,
    read_toml,
    write_toml,
    read_xml,
    write_xml,
)

from .manager import FileManager
from .batch import batch_process, FileFilter
from .archive import create_archive, extract_archive, list_archive_contents
from .sync import sync_folders
from .path import (
    normalize_path,
    get_filename,
    get_extension,
    change_extension,
    ensure_dir,
    get_relative_path,
    is_subpath,
)
from .safety import (
    is_safe_path,
    validate_filename,
    get_safe_filename,
    backup_file,
)

__version__ = "1.0.0"
__author__ = "Bruce Studios"
__email__ = "bruce@example.com"

__all__ = [
    # Core functions
    "read_file",
    "write_file",
    "read_json",
    "write_json",
    "read_csv",
    "write_csv",
    "read_yaml",
    "write_yaml",
    "read_toml",
    "write_toml",
    "read_xml",
    "write_xml",
    
    # Classes
    "FileManager",
    
    # Batch processing
    "batch_process",
    "FileFilter",
    
    # Archive operations
    "create_archive",
    "extract_archive",
    "list_archive_contents",
    
    # Synchronization
    "sync_folders",
    
    # Path utilities
    "normalize_path",
    "get_filename",
    "get_extension",
    "change_extension",
    "ensure_dir",
    "get_relative_path",
    "is_subpath",
    
    # Safety and validation
    "is_safe_path",
    "validate_filename",
    "get_safe_filename",
    "backup_file",
]