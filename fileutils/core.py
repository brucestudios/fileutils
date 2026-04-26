"""Core file operations."""

import json
import csv
import yaml
import toml
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import logging

logger = logging.getLogger(__name__)


def read_file(
    path: Union[str, Path],
    encoding: Optional[str] = None,
    default: Any = None,
) -> Optional[str]:
    """
    Read file contents with automatic encoding detection.

    Args:
        path: Path to the file.
        encoding: Encoding to use. If None, tries to detect.
        default: Default value to return if file not found or error.

    Returns:
        File contents as string, or default if error.
    """
    try:
        path_obj = Path(path)
        if not path_obj.is_file():
            logger.warning(f"File not found: {path}")
            return default

        # If encoding not provided, try to detect
        if encoding is None:
            # Try utf-8 first, then fallback to latin-1
            try:
                return path_obj.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                return path_obj.read_text(encoding="latin-1")
        else:
            return path_obj.read_text(encoding=encoding)
    except Exception as e:
        logger.error(f"Error reading file {path}: {e}")
        return default


def write_file(
    path: Union[str, Path],
    content: Union[str, bytes],
    encoding: str = "utf-8",
    create_dirs: bool = True,
    backup: bool = False,
) -> bool:
    """
    Write content to a file.

    Args:
        path: Path to the file.
        content: Content to write (string or bytes).
        encoding: Encoding for string content.
        create_dirs: Create parent directories if they don't exist.
        backup: Create a backup of the file if it exists.

    Returns:
        True if successful, False otherwise.
    """
    try:
        path_obj = Path(path)
        if create_dirs:
            path_obj.parent.mkdir(parents=True, exist_ok=True)

        if backup and path_obj.is_file():
            backup_file(path_obj)

        if isinstance(content, str):
            path_obj.write_text(content, encoding=encoding)
        else:
            path_obj.write_bytes(content)
        return True
    except Exception as e:
        logger.error(f"Error writing file {path}: {e}")
        return False


def read_json(path: Union[str, Path], default: Any = None) -> Any:
    """
    Read and parse JSON file.

    Args:
        path: Path to the JSON file.
        default: Default value to return on error.

    Returns:
        Parsed JSON data or default.
    """
    try:
        content = read_file(path)
        if content is None:
            return default
        return json.loads(content)
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing JSON file {path}: {e}")
        return default
    except Exception as e:
        logger.error(f"Error reading JSON file {path}: {e}")
        return default


def write_json(
    path: Union[str, Path],
    data: Any,
    indent: int = 2,
    ensure_ascii: bool = False,
) -> bool:
    """
    Write data as JSON file.

    Args:
        path: Path to the JSON file.
        data: Data to serialize.
        indent: Indentation level.
        ensure_ascii: Whether to escape non-ASCII characters.

    Returns:
        True if successful, False otherwise.
    """
    try:
        content = json.dumps(data, indent=indent, ensure_ascii=ensure_ascii)
        return write_file(path, content)
    except Exception as e:
        logger.error(f"Error writing JSON file {path}: {e}")
        return False


def read_csv(
    path: Union[str, Path],
    delimiter: str = ",",
    has_header: bool = True,
) -> List[Dict[str, Any]]:
    """
    Read CSV file as list of dictionaries.

    Args:
        path: Path to the CSV file.
        delimiter: Field delimiter.
        has_header: Whether the first row is a header.

    Returns:
        List of dictionaries representing the rows.
    """
    try:
        with open(path, newline="", encoding="utf-8") as csvfile:
            if has_header:
                reader = csv.DictReader(csvfile, delimiter=delimiter)
            else:
                reader = csv.reader(csvfile, delimiter=delimiter)
                # If no header, we return list of lists? But spec says list of dicts.
                # We'll assume has_header=True for dict output, otherwise we need to adjust.
                # For simplicity, we'll only support has_header=True for dict output.
                # If has_header is False, we return list of lists (but change return type?).
                # Let's stick to the spec: return list of dicts only when has_header=True.
                # If has_header=False, we return empty list? Not ideal.
                # We'll change: if has_header=False, we return list of lists and change the return type in docstring?
                # But the spec says list of dictionaries. So we'll only support has_header=True.
                # We'll raise an error if has_header=False for now.
                raise ValueError("has_header=False not supported for dict output")
            return list(reader)
    except Exception as e:
        logger.error(f"Error reading CSV file {path}: {e}")
        return []


def write_csv(
    path: Union[str, Path],
    data: List[Dict[str, Any]],
    delimiter: str = ",",
) -> bool:
    """
    Write list of dictionaries as CSV file.

    Args:
        path: Path to the CSV file.
        data: List of dictionaries (each dict is a row).
        delimiter: Field delimiter.

    Returns:
        True if successful, False otherwise.
    """
    try:
        if not data:
            # Write empty file or just header? We'll write header only if we know fieldnames.
            # Since we don't, we'll write nothing.
            write_file(path, "")
            return True

        fieldnames = data[0].keys()
        with open(path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=delimiter)
            writer.writeheader()
            writer.writerows(data)
        return True
    except Exception as e:
        logger.error(f"Error writing CSV file {path}: {e}")
        return False


def read_yaml(path: Union[str, Path]) -> Any:
    """
    Read YAML file.

    Args:
        path: Path to the YAML file.

    Returns:
        Parsed YAML data.
    """
    try:
        content = read_file(path)
        if content is None:
            return None
        return yaml.safe_load(content)
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML file {path}: {e}")
        return None
    except Exception as e:
        logger.error(f"Error reading YAML file {path}: {e}")
        return None


def write_yaml(path: Union[str, Path], data: Any) -> bool:
    """
    Write data as YAML file.

    Args:
        path: Path to the YAML file.
        data: Data to serialize.

    Returns:
        True if successful, False otherwise.
    """
    try:
        content = yaml.dump(data, default_flow_style=False)
        return write_file(path, content)
    except Exception as e:
        logger.error(f"Error writing YAML file {path}: {e}")
        return False


def read_toml(path: Union[str, Path]) -> Any:
    """
    Read TOML file.

    Args:
        path: Path to the TOML file.

    Returns:
        Parsed TOML data.
    """
    try:
        content = read_file(path)
        if content is None:
            return None
        return toml.loads(content)
    except toml.TomlDecodeError as e:
        logger.error(f"Error parsing TOML file {path}: {e}")
        return None
    except Exception as e:
        logger.error(f"Error reading TOML file {path}: {e}")
        return None


def write_toml(path: Union[str, Path], data: Any) -> bool:
    """
    Write data as TOML file.

    Args:
        path: Path to the TOML file.
        data: Data to serialize.

    Returns:
        True if successful, False otherwise.
    """
    try:
        content = toml.dumps(data)
        return write_file(path, content)
    except Exception as e:
        logger.error(f"Error writing TOML file {path}: {e}")
        return False


def read_xml(path: Union[str, Path]) -> Optional[ET.Element]:
    """
    Read XML file as ElementTree.

    Args:
        path: Path to the XML file.

    Returns:
        Root element of the XML tree or None on error.
    """
    try:
        tree = ET.parse(path)
        return tree.getroot()
    except ET.ParseError as e:
        logger.error(f"Error parsing XML file {path}: {e}")
        return None
    except Exception as e:
        logger.error(f"Error reading XML file {path}: {e}")
        return None


def write_xml(
    path: Union[str, Path],
    element: ET.Element,
    encoding: str = "utf-8",
    xml_declaration: bool = True,
) -> bool:
    """
    Write ElementTree as XML file.

    Args:
        path: Path to the XML file.
        element: Root element to write.
        encoding: Encoding for the XML file.
        xml_declaration: Whether to include XML declaration.

    Returns:
        True if successful, False otherwise.
    """
    try:
        tree = ET.ElementTree(element)
        tree.write(path, encoding=encoding, xml_declaration=xml_declaration)
        return True
    except Exception as e:
        logger.error(f"Error writing XML file {path}: {e}")
        return False