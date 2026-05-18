"""Pydantic models for request/response validation and internal data structures."""

from typing import List, Optional
from pydantic import BaseModel, Field


class GenerationRequest(BaseModel):
    """Request model for CTF challenge file generation."""
    prompt: str = Field(..., description="Natural language challenge description")


class GenerationResponse(BaseModel):
    """Response model containing generated CTF challenge files."""
    docker_compose: str = Field(..., description="Generated docker-compose.yml content")
    dockerfile: str = Field(..., description="Generated Dockerfile content")
    entrypoint: str = Field(..., description="Generated entrypoint.sh content")
    generation_id: str = Field(..., description="8-character hexadecimal generation ID")
    output_path: str = Field(..., description="Filesystem path to generation directory")
    challenge_path: str = Field(..., description="Relative path for lab-service (e.g., 'generated/abc123')")
    challenge_id: Optional[int] = Field(None, description="CTFd challenge ID (integer)")
    challenge_name: Optional[str] = Field(None, description="CTFd challenge name")


class ErrorResponse(BaseModel):
    """Response model for error cases."""
    error: str = Field(..., description="Error type: validation_error, generation_error, syntax_error, timeout_error")
    details: Optional[str] = Field(None, description="Detailed error message")


class ExtractedSpecs(BaseModel):
    """Internal model for extracted challenge specifications."""
    challenge_name: str = Field(..., description="Name of the CTF challenge")
    description: str = Field(..., description="Challenge description")
    ports: List[int] = Field(default_factory=list, description="List of ports used by the challenge")
    base_image: str = Field(..., description="Base Docker image for the challenge")
    difficulty: str = Field(..., description="Challenge difficulty: easy, medium, or hard")
    protocol: str = Field(..., description="Primary protocol: http, https, tcp, or udp")
    category: str = Field(..., description="Challenge category: web, crypto, pwn, reverse, forensics, or misc")
    flag: Optional[str] = Field(None, description="The flag for the challenge (e.g., 'FLAG{...}')")


class ValidationResult(BaseModel):
    """Result of file syntax validation."""
    is_valid: bool = Field(..., description="Whether the file is syntactically valid")
    error_message: Optional[str] = Field(None, description="Error message if validation failed")
    file_type: str = Field(..., description="Type of file: docker-compose, dockerfile, or entrypoint")

class ChatRequest(BaseModel):
    """Request model for conversational CTF challenge generation."""
    thread_id: str = Field(..., description="Unique thread identifier for the session")
    message: str = Field(..., description="User message")

class ChatResponse(BaseModel):
    """Response model for conversational CTF challenge generation."""
    thread_id: str = Field(..., description="Unique thread identifier for the session")
    response: str = Field(..., description="Agent response message")
    phase: str = Field(..., description="Current agent phase")
    challenge_id: Optional[int] = Field(None, description="CTFd challenge ID if generated")
    challenge_path: Optional[str] = Field(None, description="Path to challenge files if generated")
    error: Optional[str] = Field(None, description="Error message if any")
