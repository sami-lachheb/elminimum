"""File writer tools for atomic filesystem operations.

This module provides stateless utility functions for:
- Generating unique identifiers
- Creating directories with permissions
- Writing files with permissions

All functions are synchronous and raise exceptions on failure.
"""

import secrets
from pathlib import Path


def generate_id() -> str:
    """Generate 8-character hexadecimal identifier using cryptographic randomness.
    
    Returns:
        str: 8-character hex string (e.g., "a3f7b2c1")
    
    Raises:
        RuntimeError: If random generation fails
    """
    try:
        return secrets.token_hex(4)
    except Exception as e:
        raise RuntimeError(f"Failed to generate ID: {e}")


def create_directory(path: Path, permissions: int = 0o755) -> Path:
    """Create directory with specified permissions.
    
    Creates parent directories if needed.
    
    Args:
        path: Directory path to create
        permissions: Unix permissions (default: 0o755)
    
    Returns:
        Path: Created directory path
    
    Raises:
        PermissionError: If insufficient permissions
        OSError: If disk space exhausted or other filesystem error
    """
    path.mkdir(parents=True, exist_ok=True)
    path.chmod(permissions)
    return path


def write_file(path: Path, content: str, permissions: int = 0o644) -> Path:
    """Write content to file with specified permissions.
    
    Args:
        path: File path to write
        content: File content as string
        permissions: Unix permissions (default: 0o644)
    
    Returns:
        Path: Written file path
    
    Raises:
        PermissionError: If insufficient permissions
        OSError: If disk space exhausted or other filesystem error
    """
    path.write_text(content)
    path.chmod(permissions)
    return path
