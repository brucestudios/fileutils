# FileUtils

A comprehensive Python library for file operations with intuitive interfaces, robust error handling, and extensive format support.

## Features

- **Simple File Operations**: Read/write files with automatic encoding detection
- **Batch Processing**: Process multiple files with filtering and transformation options
- **Format Support**: JSON, CSV, YAML, TOML, XML, and plain text handling
- **Path Manipulation**: Advanced path utilities with pattern matching
- **Backup & Sync**: Automatic backup creation and folder synchronization
- **Archive Handling**: ZIP, TAR, GZIP compression/decompression
- **Metadata**: File information extraction and comparison
- **Security**: Safe file operations with path validation
- **Logging**: Built-in logging with configurable verbosity
- **Type Hints**: Full type annotation for IDE support
- **Async Support**: Async versions of all major operations

## Installation

```bash
pip install fileutils
```

Or from source:

```bash
pip install .
```

## Quick Start

### Basic File Operations

```python
from fileutils import read_file, write_file, FileManager

# Read a file
content = read_file('data.txt')

# Write a file
write_file('output.txt', 'Hello, World!')

# Using FileManager for advanced operations
fm = FileManager()
fm.copy('source.txt', 'backup/source.txt')
```

### Working with Different Formats

```python
from fileutils import read_json, write_csv, read_yaml

# JSON handling
data = read_json('config.json')
data['new_key'] = 'value'
write_json('updated_config.json', data)

# CSV processing
rows = read_csv('data.csv')
filtered = [row for row in rows if int(row['age']) > 18]
write_csv('adults.csv', filtered)

# YAML support
config = read_yaml('settings.yaml')
```

### Batch Operations

```python
from fileutils import batch_process, FileFilter

# Process all Python files in a directory
def process_py_file(filepath):
    content = read_file(filepath)
    return content.upper()

results = batch_process(
    'src/',
    process_py_file,
    filter=FileFilter(extensions=['.py']),
    recursive=True
)

# Save results
for i, (filepath, result) in enumerate(results):
    write_file(f'processed/{i}_{filepath.name}', result)
```

### Archive Operations

```python
from fileutils import create_archive, extract_archive

# Create a ZIP archive
create_archive('backup.zip', ['src/', 'docs/', 'README.md'])

# Extract an archive
extract_archive('archive.tar.gz', 'extracted/')
```

### File Synchronization

```python
from fileutils import sync_folders

# Sync two folders (destination will match source)
sync_folders('source/', 'backup/', delete_extraneous=True)
```

## API Reference

### Core Functions

#### `read_file(path, encoding=None, default=None)`
Read file contents with automatic encoding detection.

#### `write_file(path, content, encoding='utf-8', create_dirs=True, backup=False)`
Write content to a file with optional backup creation.

#### `read_json(path, default=None)`
Read and parse JSON file.

#### `write_json(path, data, indent=2, ensure_ascii=False)`
Write data as JSON file.

#### `read_csv(path, delimiter=',', has_header=True)`
Read CSV file as list of dictionaries.

#### `write_csv(path, data, delimiter=',')`
Write list of dictionaries as CSV file.

#### `read_yaml(path)`
Read YAML file (requires PyYAML).

#### `write_yaml(path, data)`
Write data as YAML file.

#### `read_toml(path)`
Read TOML file (requires toml).

#### `write_toml(path, data)`
Write data as TOML file.

#### `read_xml(path)`
Read XML file as ElementTree.

#### `write_xml(path, element, encoding='utf-8', xml_declaration=True)`
Write ElementTree as XML file.

### FileManager Class

Provides high-level file operations with safety checks.

#### `copy(src, dst, preserve_metadata=True, follow_symlinks=False)`
Copy file or directory.

#### `move(src, dst, create_dirs=True)`
Move file or directory.

#### `delete(path, recursive=False, force=False)`
Delete file or directory safely.

#### `exists(path)`
Check if file/directory exists.

#### `is_file(path)`
Check if path is a file.

#### `is_dir(path)`
Check if path is a directory.

#### `get_size(path)`
Get file size in bytes.

#### `get_modified_time(path)`
Get last modification timestamp.

#### `list_dir(path, pattern=None, recursive=False)`
List directory contents with optional filtering.

#### `find_files(pattern, root='.', recursive=True)`
Find files matching glob pattern.

### Batch Processing

#### `batch_process(root, func, filter=None, recursive=False, max_workers=None)`
Process multiple files with a function, optionally in parallel.

#### `FileFilter(extensions=None, exclude_extensions=None, min_size=None, max_size=None, contains=None, excludes=None)`
Create file filter for batch operations.

### Archive Operations

#### `create_archive(archive_path, files_or_dirs, format='zip', compression_level=6)`
Create archive (zip, tar, gz, bz2, xz).

#### `extract_archive(archive_path, extract_dir, format=None)`
Extract archive to directory.

#### `list_archive_contents(archive_path, format=None)`
List contents of archive without extracting.

### Synchronization

#### `sync_folders(source, destination, delete_extraneous=False, copy_function=None)`
Synchronize two folders.

### Path Utilities

#### `normalize_path(path)`
Normalize path separators and resolve relative components.

#### `get_filename(path, include_extension=True)`
Get filename from path.

#### `get_extension(path)`
Get file extension.

#### `change_extension(path, new_extension)`
Change file extension.

#### `ensure_dir(path)`
Ensure directory exists, create if needed.

#### `get_relative_path(path, base)`
Get relative path from base directory.

#### `is_subpath(path, parent)`
Check if path is within parent directory.

### Safety & Validation

#### `is_safe_path(path, base=None)`
Check if path is safe (no directory traversal).

#### `validate_filename(filename)`
Validate filename for cross-platform compatibility.

#### `get_safe_filename(filename)`
Generate safe filename by removing/replacing invalid characters.

#### `backup_file(path, backup_dir=None, timestamp=True)`
Create backup of file with optional timestamp.

## Development

### Running Tests

```bash
# Install test dependencies
pip install -e .[test]

# Run tests
pytest

# Run with coverage
pytest --cov=fileutils --cov-report=html
```

### Code Style

We use Black for code formatting and Ruff for linting:

```bash
# Format code
black .

# Lint code
ruff check .

# Auto-fix linting issues
ruff check --fix .
```

### Building Distribution

```bash
# Install build tools
pip install build twine

# Build distribution
python -m build

# Upload to TestPyPI
twine upload --repository testpypi dist/*

# Upload to PyPI
twine upload dist/*
```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for detailed version history.

## Acknowledgments

- Inspired by various file utility libraries
- Built with modern Python practices
- Thanks to all contributors and users