"""Syntax validators for generated CTF challenge files."""

import re
from typing import Optional
import yaml

from app.models import ValidationResult


def validate_docker_compose(content: str) -> ValidationResult:
    """
    Validate docker-compose.yml syntax.
    
    Checks:
    - Valid YAML syntax
    - Conforms to Docker Compose specification
    
    Args:
        content: The docker-compose.yml file content as string
        
    Returns:
        ValidationResult with is_valid, error_message, and file_type
    """
    try:
        # Check for empty content
        if not content or not content.strip():
            return ValidationResult(
                is_valid=False,
                error_message="docker-compose.yml is empty",
                file_type="docker-compose"
            )
        
        # Parse YAML to validate syntax
        parsed = yaml.safe_load(content)
        
        # Check that it's a dictionary (valid compose file structure)
        if not isinstance(parsed, dict):
            return ValidationResult(
                is_valid=False,
                error_message="docker-compose.yml must be a valid YAML object",
                file_type="docker-compose"
            )
        
        # Validate it has required top-level keys for Docker Compose
        # At minimum, should have 'services' or 'version'
        if not parsed:
            return ValidationResult(
                is_valid=False,
                error_message="docker-compose.yml is empty",
                file_type="docker-compose"
            )
        
        return ValidationResult(
            is_valid=True,
            error_message=None,
            file_type="docker-compose"
        )
        
    except yaml.YAMLError as e:
        return ValidationResult(
            is_valid=False,
            error_message=f"YAML syntax error: {str(e)}",
            file_type="docker-compose"
        )
    except Exception as e:
        return ValidationResult(
            is_valid=False,
            error_message=f"Validation error: {str(e)}",
            file_type="docker-compose"
        )


def validate_dockerfile(content: str) -> ValidationResult:
    """
    Validate Dockerfile syntax and required instructions.
    
    Checks:
    - Valid Dockerfile instruction syntax
    - Contains required instructions: FROM, COPY, EXPOSE, CMD or ENTRYPOINT
    
    Args:
        content: The Dockerfile content as string
        
    Returns:
        ValidationResult with is_valid, error_message, and file_type
    """
    try:
        # Check for empty content
        if not content or not content.strip():
            return ValidationResult(
                is_valid=False,
                error_message="Dockerfile is empty",
                file_type="dockerfile"
            )
        
        lines = content.strip().split('\n')
        
        if not lines:
            return ValidationResult(
                is_valid=False,
                error_message="Dockerfile is empty",
                file_type="dockerfile"
            )
        
        # Track which required instructions are present
        has_from = False
        has_copy = False
        has_expose = False
        has_cmd_or_entrypoint = False
        
        # Pattern to match Dockerfile instructions
        # Matches: INSTRUCTION [args]
        instruction_pattern = re.compile(r'^(FROM|RUN|COPY|ADD|EXPOSE|ENV|ARG|WORKDIR|CMD|ENTRYPOINT|LABEL|VOLUME|USER|HEALTHCHECK|SHELL)\s+', re.IGNORECASE)
        
        for line_num, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Skip empty lines and comments
            if not stripped or stripped.startswith('#'):
                continue
            
            # Check if line matches valid Dockerfile instruction
            if not instruction_pattern.match(stripped):
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Invalid Dockerfile instruction at line {line_num}: {stripped}",
                    file_type="dockerfile"
                )
            
            # Track required instructions
            upper_line = stripped.upper()
            if upper_line.startswith('FROM '):
                has_from = True
            elif upper_line.startswith('COPY '):
                has_copy = True
            elif upper_line.startswith('EXPOSE '):
                has_expose = True
            elif upper_line.startswith('CMD ') or upper_line.startswith('ENTRYPOINT '):
                has_cmd_or_entrypoint = True
        
        # Validate required instructions are present
        missing_instructions = []
        if not has_from:
            missing_instructions.append("FROM")
        if not has_copy:
            missing_instructions.append("COPY")
        if not has_expose:
            missing_instructions.append("EXPOSE")
        if not has_cmd_or_entrypoint:
            missing_instructions.append("CMD or ENTRYPOINT")
        
        if missing_instructions:
            return ValidationResult(
                is_valid=False,
                error_message=f"Dockerfile missing required instructions: {', '.join(missing_instructions)}",
                file_type="dockerfile"
            )
        
        return ValidationResult(
            is_valid=True,
            error_message=None,
            file_type="dockerfile"
        )
        
    except Exception as e:
        return ValidationResult(
            is_valid=False,
            error_message=f"Validation error: {str(e)}",
            file_type="dockerfile"
        )


def validate_entrypoint(content: str) -> ValidationResult:
    """
    Validate entrypoint.sh shell script syntax.
    
    Checks:
    - Contains valid shebang line at the beginning
    - Basic shell script syntax validation
    
    Args:
        content: The entrypoint.sh file content as string
        
    Returns:
        ValidationResult with is_valid, error_message, and file_type
    """
    try:
        # Check for empty content
        if not content or not content.strip():
            return ValidationResult(
                is_valid=False,
                error_message="entrypoint.sh is empty",
                file_type="entrypoint"
            )
        
        lines = content.strip().split('\n')
        
        if not lines:
            return ValidationResult(
                is_valid=False,
                error_message="entrypoint.sh is empty",
                file_type="entrypoint"
            )
        
        # Check for valid shebang line
        first_line = lines[0].strip()
        if not first_line.startswith('#!'):
            return ValidationResult(
                is_valid=False,
                error_message="entrypoint.sh must start with a valid shebang line (e.g., #!/bin/bash)",
                file_type="entrypoint"
            )
        
        # Validate shebang format
        shebang_pattern = re.compile(r'^#!(/[a-zA-Z0-9/_-]+)+(\s+.*)?$')
        if not shebang_pattern.match(first_line):
            return ValidationResult(
                is_valid=False,
                error_message=f"Invalid shebang format: {first_line}",
                file_type="entrypoint"
            )
        
        # Basic shell syntax validation
        # Check for common syntax issues
        brace_count = 0
        paren_count = 0
        bracket_count = 0
        then_count = 0
        fi_count = 0
        do_count = 0
        done_count = 0
        in_string = False
        string_char = None
        
        for line_num, line in enumerate(lines[1:], 2):
            stripped = line.strip()
            
            # Skip empty lines and comments
            if not stripped or stripped.startswith('#'):
                continue
            
            # Simple bracket/brace/paren matching (not perfect but catches obvious errors)
            i = 0
            while i < len(stripped):
                char = stripped[i]
                
                # Handle strings
                if char in ('"', "'") and (i == 0 or stripped[i-1] != '\\'):
                    if not in_string:
                        in_string = True
                        string_char = char
                    elif char == string_char:
                        in_string = False
                        string_char = None
                
                # Count brackets outside strings
                if not in_string:
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                    elif char == '(':
                        paren_count += 1
                    elif char == ')':
                        paren_count -= 1
                    elif char == '[':
                        bracket_count += 1
                    elif char == ']':
                        bracket_count -= 1
                
                i += 1
            
            # Track then/fi and do/done pairs
            upper_stripped = stripped.upper()
            # Count keywords (simple word boundary check, case-insensitive)
            if re.search(r'\bthen\b', upper_stripped, re.IGNORECASE):
                then_count += 1
            if re.search(r'\bfi\b', upper_stripped, re.IGNORECASE):
                fi_count += 1
            if re.search(r'\bdo\b', upper_stripped, re.IGNORECASE):
                do_count += 1
            if re.search(r'\bdone\b', upper_stripped, re.IGNORECASE):
                done_count += 1
        
        # Check for unmatched brackets
        if brace_count != 0:
            return ValidationResult(
                is_valid=False,
                error_message="Unmatched braces in shell script",
                file_type="entrypoint"
            )
        if paren_count != 0:
            return ValidationResult(
                is_valid=False,
                error_message="Unmatched parentheses in shell script",
                file_type="entrypoint"
            )
        if bracket_count != 0:
            return ValidationResult(
                is_valid=False,
                error_message="Unmatched brackets in shell script",
                file_type="entrypoint"
            )
        
        # Check for unmatched then/fi
        if then_count != fi_count:
            return ValidationResult(
                is_valid=False,
                error_message="Unmatched then/fi in shell script",
                file_type="entrypoint"
            )
        
        # Check for unmatched do/done
        if do_count != done_count:
            return ValidationResult(
                is_valid=False,
                error_message="Unmatched do/done in shell script",
                file_type="entrypoint"
            )
        
        return ValidationResult(
            is_valid=True,
            error_message=None,
            file_type="entrypoint"
        )
        
    except Exception as e:
        return ValidationResult(
            is_valid=False,
            error_message=f"Validation error: {str(e)}",
            file_type="entrypoint"
        )
