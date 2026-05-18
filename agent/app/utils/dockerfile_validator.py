"""Dockerfile validation utilities for checking required LABELs and EXPOSE instructions."""

import re
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class DockerfileValidationError(Exception):
    """Raised when Dockerfile validation fails."""
    pass


def validate_dockerfile_labels(dockerfile_content: str) -> Dict[str, Optional[str]]:
    """
    Validate that Dockerfile contains required LABEL instructions.
    
    Required LABELs:
    - challenge.title
    - challenge.difficulty
    - challenge.protocol
    - challenge.category
    
    Args:
        dockerfile_content: Content of the Dockerfile
        
    Returns:
        Dictionary with extracted label values
        
    Raises:
        DockerfileValidationError: If required LABELs are missing
    """
    required_labels = [
        "challenge.title",
        "challenge.difficulty",
        "challenge.protocol",
        "challenge.category",
    ]
    
    extracted_labels = {}
    
    # Parse LABEL instructions (supports both formats: LABEL key=value and LABEL key="value")
    label_pattern = re.compile(r'^\s*LABEL\s+([a-zA-Z0-9._-]+)\s*=\s*["\']?([^"\'\n]+)["\']?\s*$', re.MULTILINE)
    
    for match in label_pattern.finditer(dockerfile_content):
        label_key = match.group(1)
        label_value = match.group(2).strip('"\'')
        extracted_labels[label_key] = label_value
    
    # Check for missing required labels
    missing_labels = [label for label in required_labels if label not in extracted_labels]
    
    if missing_labels:
        raise DockerfileValidationError(
            f"Dockerfile missing required LABELs: {', '.join(missing_labels)}"
        )
    
    # Validate difficulty value
    valid_difficulties = ["easy", "medium", "hard"]
    difficulty = extracted_labels.get("challenge.difficulty", "").lower()
    if difficulty not in valid_difficulties:
        raise DockerfileValidationError(
            f"Invalid difficulty '{difficulty}'. Must be one of: {', '.join(valid_difficulties)}"
        )
    
    # Validate protocol value
    valid_protocols = ["http", "https", "tcp", "udp"]
    protocol = extracted_labels.get("challenge.protocol", "").lower()
    if protocol not in valid_protocols:
        raise DockerfileValidationError(
            f"Invalid protocol '{protocol}'. Must be one of: {', '.join(valid_protocols)}"
        )
    
    # Validate category value
    valid_categories = ["web", "crypto", "pwn", "reverse", "forensics", "misc"]
    category = extracted_labels.get("challenge.category", "").lower()
    if category not in valid_categories:
        raise DockerfileValidationError(
            f"Invalid category '{category}'. Must be one of: {', '.join(valid_categories)}"
        )
    
    logger.info(f"Dockerfile validation passed. Labels: {extracted_labels}")
    return extracted_labels


def validate_dockerfile_expose(dockerfile_content: str) -> List[int]:
    """
    Validate that Dockerfile contains at least one EXPOSE instruction.
    
    Args:
        dockerfile_content: Content of the Dockerfile
        
    Returns:
        List of exposed port numbers
        
    Raises:
        DockerfileValidationError: If no EXPOSE instructions found
    """
    # Parse EXPOSE instructions (supports multiple ports per line)
    expose_pattern = re.compile(r'^\s*EXPOSE\s+(.+)$', re.MULTILINE)
    
    exposed_ports = []
    
    for match in expose_pattern.finditer(dockerfile_content):
        ports_str = match.group(1).strip()
        # Split by whitespace to handle multiple ports
        port_tokens = ports_str.split()
        
        for token in port_tokens:
            # Remove protocol suffix if present (e.g., "8080/tcp" -> "8080")
            port_str = token.split('/')[0]
            try:
                port = int(port_str)
                if 1 <= port <= 65535:
                    exposed_ports.append(port)
                else:
                    logger.warning(f"Invalid port number in EXPOSE: {port}")
            except ValueError:
                logger.warning(f"Could not parse port number: {token}")
    
    if not exposed_ports:
        raise DockerfileValidationError(
            "Dockerfile must contain at least one EXPOSE instruction"
        )
    
    logger.info(f"Dockerfile exposes ports: {exposed_ports}")
    return exposed_ports


def validate_dockerfile(dockerfile_content: str) -> Dict[str, any]:
    """
    Validate Dockerfile contains all required metadata.
    
    Checks:
    - Required LABEL instructions (title, difficulty, protocol, category)
    - At least one EXPOSE instruction
    - CMD or ENTRYPOINT instruction
    
    Args:
        dockerfile_content: Content of the Dockerfile
        
    Returns:
        Dictionary with validation results:
        - labels: Dict of extracted labels
        - ports: List of exposed ports
        - has_entrypoint: Boolean indicating CMD/ENTRYPOINT presence
        
    Raises:
        DockerfileValidationError: If validation fails
    """
    # Validate LABELs
    labels = validate_dockerfile_labels(dockerfile_content)
    
    # Validate EXPOSE instructions
    ports = validate_dockerfile_expose(dockerfile_content)
    
    # Check for CMD or ENTRYPOINT
    cmd_pattern = re.compile(r'^\s*(CMD|ENTRYPOINT)\s+', re.MULTILINE)
    has_entrypoint = bool(cmd_pattern.search(dockerfile_content))
    
    if not has_entrypoint:
        raise DockerfileValidationError(
            "Dockerfile must contain CMD or ENTRYPOINT instruction"
        )
    
    logger.info("Dockerfile validation completed successfully")
    
    return {
        "labels": labels,
        "ports": ports,
        "has_entrypoint": has_entrypoint,
    }
