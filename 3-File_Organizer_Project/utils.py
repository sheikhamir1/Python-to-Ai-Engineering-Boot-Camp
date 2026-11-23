"""
Utility function for file organization, hashing, and logging setup
"""

import hashlib
import logging
from pathlib import Path
from typing import Dict , List , Set
from collections import defaultdict
from rich.console import Console

# -------------------------------------------------------
console = Console()


# Extension to category mappings
EXTENSION_MAPPINGS = {
    'Images': {'.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp'},
    'Documents': {'.pdf', '.docx', '.txt', '.xlsx', '.pptx', '.csv'},
    'Media': {'.mp4', '.mp3', '.wav', '.mkv', '.mov'},
    'Code': {'.py', '.js', '.html', '.css', '.json', '.cpp'},
    'Archives': {'.zip', '.tar', '.gz', '.rar'},
}

def setup_logging(log_file: Path = Path.home() / '.file_organizer.log') -> logging.Logger:
    """
    Configure logging to write to a file with detailed formatting.
    
    Args:
        log_file: Path to the log file
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger('FileOrganizer')
    logger.setLevel(logging.DEBUG)
    
    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger
    
    file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    
    return logger

def get_file_category(file_path: Path) -> str:
    """
    Determine the category of a file based on its extension.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Category name (e.g., 'Images', 'Documents', 'Others')
    """
    extension = file_path.suffix.lower() 
    
    for category, extensions in EXTENSION_MAPPINGS.items():
        if extension in extensions:
            return category
    
    return 'Others'

def compute_file_hash(file_path: Path, chunk_size: int = 8192) -> str:
    """
    Compute SHA-256 hash of a file efficiently using chunked reading.
    
    Args:
        file_path: Path to the file
        chunk_size: Size of chunks to read (default 8KB)
        
    Returns:
        Hexadecimal hash string
    """
    sha256_hash = hashlib.sha256()
    
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except Exception as e:
        console.print(f"[red]Error hashing {file_path}: {e}[/red]")
        return ""

def find_duplicates(files: List[Path], logger: logging.Logger) -> Dict[str, List[Path]]:
    """
    Efficiently detect duplicate files using size-first, then hash comparison.
    
    Algorithm:
    1. Group files by size (O(N) time)
    2. Only compute hashes for files with matching sizes
    3. Group by hash to identify true duplicates
    
    Args:
        files: List of file paths to check
        logger: Logger instance
        
    Returns:
        Dictionary mapping hash -> list of duplicate file paths
    """
    logger.info(f"Starting duplicate detection for {len(files)} files")
    
    # Step 1: Group by file size
    size_groups = defaultdict(list)
    for file_path in files:
        try:
            size = file_path.stat().st_size
            size_groups[size].append(file_path)
        except (OSError, PermissionError) as e:
            logger.warning(f"Cannot access {file_path}: {e}")
            continue

    # print("size_groups", size_groups)

    # Step 2: Only hash files with matching sizes
    hash_groups = defaultdict(list)
    potential_duplicates = [
        file_list for file_list in size_groups.values() if len(file_list) > 1
    ]

    # print("potential_duplicates", potential_duplicates)

    
    total_to_hash = sum(len(group) for group in potential_duplicates)
    logger.info(f"Found {total_to_hash} files with matching sizes, computing hashes...")
    
    for file_list in potential_duplicates:
        for file_path in file_list:
            file_hash = compute_file_hash(file_path)
            # print(file_hash)
            if file_hash:
                hash_groups[file_hash].append(file_path)

    # print("hash_groups",hash_groups)
    
    # Step 3: Filter to only actual duplicates (hash appears more than once)
    duplicates = {
        file_hash: file_list
        for file_hash, file_list in hash_groups.items()
        if len(file_list) > 1
    }
    # print("duplicates",duplicates)
    
    total_duplicates = sum(len(files) - 1 for files in duplicates.values())
    logger.info(f"Found {total_duplicates} duplicate files across {len(duplicates)} groups")
    
    return duplicates

def is_hidden(path: Path) -> bool:
    """
    Check if a file or directory is hidden (starts with a dot).
    
    Args:
        path: Path to check
        
    Returns:
        True if hidden, False otherwise
    """
    return path.name.startswith('.')

def get_unique_filename(directory: Path, filename: str) -> Path:
    """
    Generate a unique filename by appending _copy1, _copy2, etc.
    
    Args:
        directory: Target directory
        filename: Original filename
        
    Returns:
        Unique file path
    """
    file_path = directory / filename
    
    if not file_path.exists():
        return file_path
    
    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    
    while file_path.exists():
        new_name = f"{stem}_copy{counter}{suffix}"
        file_path = directory / new_name
        counter += 1
    
    return file_path

def get_date_category(file_path: Path) -> str:


    """
    Get the creation date category in YYYY-MM format.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Date string in YYYY-MM format
    """
    try:
        # Use birth time if available, otherwise modification time
        stat = file_path.stat()
        timestamp = getattr(stat, 'st_birthtime', stat.st_mtime)
        
        from datetime import datetime
        date = datetime.fromtimestamp(timestamp)
        return date.strftime('%Y-%m')
    except Exception:
        return 'Unknown-Date'



    