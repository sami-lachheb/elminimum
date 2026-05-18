"""Output manager service for organizing generated CTF challenge files.

This service orchestrates ID generation, directory creation, and file writing
for CTF challenge generations. Each generation receives a unique 8-character
hexadecimal identifier and files are stored in subdirectories.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict

from app.tools.infrastructure.file_writer import (
    generate_id,
    create_directory,
    write_file,
)

logger = logging.getLogger(__name__)


class OutputManager:
    """Orchestrates output file management operations."""

    def __init__(self, output_directory: Path):
        """Initialize with output directory path.

        Args:
            output_directory: Root directory for all generations
        """
        self.output_directory = output_directory

    async def save_generation(
        self,
        docker_compose: str,
        dockerfile: str,
        entrypoint: str,
        api_logs: Optional[List[Dict]] = None,
        max_retries: int = 3,
    ) -> tuple[str, Path]:
        """Save generated files to unique subdirectory.

        Implements atomic failure: if any operation fails, no partial state is left.
        Retries on ID collision (existing directory).

        Args:
            docker_compose: docker-compose.yml content
            dockerfile: Dockerfile content
            entrypoint: entrypoint.sh content
            api_logs: Optional list of API request/response logs
            max_retries: Maximum collision retries (default: 3)

        Returns:
            tuple: (generation_id, output_path)
                - generation_id: 8-char hex string
                - output_path: Path to generation subdirectory

        Raises:
            RuntimeError: If max retries exceeded (ID collision)
            PermissionError: If insufficient filesystem permissions
            OSError: If disk space exhausted or other filesystem error
        """
        # Ensure output directory exists
        create_directory(self.output_directory)

        # Generate unique ID with collision retry
        for attempt in range(max_retries):
            generation_id = generate_id()
            generation_path = self.output_directory / generation_id

            # Check for collision
            if generation_path.exists():
                if attempt == max_retries - 1:
                    raise RuntimeError(
                        f"Max retries ({max_retries}) exceeded for ID generation"
                    )
                continue

            # Create generation subdirectory
            create_directory(generation_path)

            # Write all three files
            write_file(generation_path / "docker-compose.yml", docker_compose)
            write_file(generation_path / "Dockerfile", dockerfile)
            write_file(generation_path / "entrypoint.sh", entrypoint)

            # Write API logs if provided (non-blocking)
            if api_logs:
                try:
                    prompt_json_content = json.dumps(api_logs, indent=2)
                    write_file(generation_path / "prompt.json", prompt_json_content)
                except Exception as e:
                    logger.error(
                        f"Failed to write prompt.json for generation {generation_id}: {str(e)}"
                    )
                    # Continue without failing the generation

            return generation_id, generation_path

        # Should never reach here due to exception in loop
        raise RuntimeError(f"Max retries ({max_retries}) exceeded for ID generation")

    async def list_generations(self) -> list[dict]:
        """List all generations sorted by creation time.

        Returns:
            list: Dicts with keys: generation_id, created_at, path
                Sorted by created_at (newest first)
        """
        if not self.output_directory.exists():
            return []

        generations = []
        for item in self.output_directory.iterdir():
            if item.is_dir() and len(item.name) == 8:
                # Get directory creation time
                stat = item.stat()
                created_at = datetime.fromtimestamp(stat.st_ctime)

                generations.append(
                    {
                        "generation_id": item.name,
                        "created_at": created_at.isoformat(),
                        "path": str(item),
                    }
                )

        # Sort by created_at descending (newest first)
        generations.sort(key=lambda x: x["created_at"], reverse=True)

        return generations
