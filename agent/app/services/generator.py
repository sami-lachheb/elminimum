"""LangChain file generator for creating CTF challenge deployment files."""

import logging
import os
from typing import Optional, Dict, List
from pathlib import Path
from datetime import datetime
import yaml
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langsmith import traceable
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from app.utils.prompt_loader import load_prompts
from app.core.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_API_ENDPOINT,
    OPENROUTER_MODEL,
    GENERATION_TIMEOUT,
    GENERATOR_MAX_TOKENS,
)
from app.models import ExtractedSpecs
from app.services.output_manager import OutputManager
from app.utils.dockerfile_validator import validate_dockerfile, DockerfileValidationError

logger = logging.getLogger(__name__)





class FileGenerator:
    """Generator for creating CTF challenge deployment files using LangChain."""

    def __init__(self, output_manager: OutputManager):
        """Initialize the LangChain generator with OpenRouter configuration.
        
        Args:
            output_manager: OutputManager instance for file operations
        """
        self.output_manager = output_manager
        
        self.llm = ChatOpenAI(
            model=OPENROUTER_MODEL,
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_API_ENDPOINT,
            temperature=0.2,
            max_tokens=GENERATOR_MAX_TOKENS,
            timeout=GENERATION_TIMEOUT,
        )
        
        self.llm = self.llm.with_config({"run_name": "ctf_file_generation"})

        # Load prompts from YAML
        prompts = load_prompts()
        generator_config = prompts["generator"]

        # Create prompt templates for each file type
        self.docker_compose_template = PromptTemplate(
            input_variables=generator_config["docker_compose"]["variables"],
            template=generator_config["docker_compose"]["template"],
        )

        self.dockerfile_template = PromptTemplate(
            input_variables=generator_config["dockerfile"]["variables"],
            template=generator_config["dockerfile"]["template"],
        )

        self.entrypoint_template = PromptTemplate(
            input_variables=generator_config["entrypoint"]["variables"],
            template=generator_config["entrypoint"]["template"],
        )

    def _strip_markdown_fences(self, content: str) -> str:
        """
        Strip markdown code fences from LLM output.
        
        Removes patterns like:
        ```yaml
        content
        ```
        
        Or:
        ```
        content
        ```
        
        Args:
            content: Raw content from LLM
            
        Returns:
            Content with markdown fences removed
        """
        content = content.strip()
        
        # Remove opening fence with optional language identifier
        if content.startswith("```"):
            lines = content.split("\n")
            # Remove first line (opening fence)
            lines = lines[1:]
            content = "\n".join(lines)
        
        # Remove closing fence
        if content.endswith("```"):
            lines = content.split("\n")
            # Remove last line (closing fence)
            lines = lines[:-1]
            content = "\n".join(lines)
        
        return content.strip()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((TimeoutError, ConnectionError)),
        reraise=True,
    )
    @traceable
    async def generate(self, specs: ExtractedSpecs) -> Dict[str, str]:
        """
        Generate CTF challenge files and save to filesystem.

        Uses async LLM invocation with retry logic.
        Integrates with OutputManager for file persistence.

        Args:
            specs: ExtractedSpecs containing challenge specifications

        Returns:
            Dictionary with keys: docker_compose, dockerfile, entrypoint,
            generation_id, output_path

        Raises:
        Raises:
            ValueError: If generation fails validation
            TimeoutError: If LLM invocation times out (after retries)
            RuntimeError: If file writing fails
        """
        # This method is maintained for backward compatibility or direct calls
        # but the individual methods below are preferred for the graph.
        input_data = self._prepare_input_data(specs)
        api_logs = []

        dc_content, dc_log = await self.generate_docker_compose(input_data)
        api_logs.append(dc_log)

        df_content, df_log = await self.generate_dockerfile(input_data)
        api_logs.append(df_log)

        ep_content, ep_log = await self.generate_entrypoint(input_data)
        api_logs.append(ep_log)

        return await self.finalize_generation(specs, dc_content, df_content, ep_content, api_logs)

    def _prepare_input_data(self, specs: ExtractedSpecs) -> Dict[str, str]:
        """Prepare input data for LLM templates."""
        return {
            "challenge_name": specs.challenge_name,
            "description": specs.description,
            "ports": ", ".join(map(str, specs.ports)) if specs.ports else "none",
            "base_image": specs.base_image,
            "difficulty": specs.difficulty,
            "protocol": specs.protocol,
            "category": specs.category,
            "flag": specs.flag or "FLAG{placeholder}",
        }

    @traceable
    async def generate_docker_compose(self, input_data: Dict[str, str]) -> tuple[str, dict]:
        """Generate docker-compose.yml."""
        logger.debug("Generating docker-compose.yml...")
        prompt = self.docker_compose_template.format(**input_data)
        timestamp = datetime.utcnow().isoformat() + "Z"
        
        chain = self.docker_compose_template | self.llm
        response = await chain.ainvoke(input_data)
        content = response.content if hasattr(response, "content") else str(response)
        content = self._strip_markdown_fences(content)

        usage = response.response_metadata.get("token_usage", {}) if hasattr(response, "response_metadata") else {}
        log = {
            "file_type": "docker-compose",
            "prompt_text": prompt,
            "response_content": content,
            "timestamp": timestamp,
            "model": OPENROUTER_MODEL,
            "token_counts": {
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "total_tokens": usage.get("total_tokens"),
            } if usage else None
        }
        return content, log

    @traceable
    async def generate_dockerfile(self, input_data: Dict[str, str]) -> tuple[str, dict]:
        """Generate Dockerfile."""
        logger.debug("Generating Dockerfile...")
        prompt = self.dockerfile_template.format(**input_data)
        timestamp = datetime.utcnow().isoformat() + "Z"
        
        chain = self.dockerfile_template | self.llm
        response = await chain.ainvoke(input_data)
        content = response.content if hasattr(response, "content") else str(response)
        content = self._strip_markdown_fences(content)

        usage = response.response_metadata.get("token_usage", {}) if hasattr(response, "response_metadata") else {}
        log = {
            "file_type": "dockerfile",
            "prompt_text": prompt,
            "response_content": content,
            "timestamp": timestamp,
            "model": OPENROUTER_MODEL,
            "token_counts": {
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "total_tokens": usage.get("total_tokens"),
            } if usage else None
        }

        # Validate Dockerfile
        try:
            validate_dockerfile(content)
        except DockerfileValidationError as e:
            logger.error(f"Generated Dockerfile validation failed: {str(e)}")
            raise ValueError(f"Generated Dockerfile validation failed: {str(e)}")

        return content, log

    @traceable
    async def generate_entrypoint(self, input_data: Dict[str, str]) -> tuple[str, dict]:
        """Generate entrypoint.sh."""
        logger.debug("Generating entrypoint.sh...")
        prompt = self.entrypoint_template.format(**input_data)
        timestamp = datetime.utcnow().isoformat() + "Z"
        
        chain = self.entrypoint_template | self.llm
        response = await chain.ainvoke(input_data)
        content = response.content if hasattr(response, "content") else str(response)
        content = self._strip_markdown_fences(content)

        usage = response.response_metadata.get("token_usage", {}) if hasattr(response, "response_metadata") else {}
        log = {
            "file_type": "entrypoint",
            "prompt_text": prompt,
            "response_content": content,
            "timestamp": timestamp,
            "model": OPENROUTER_MODEL,
            "token_counts": {
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "total_tokens": usage.get("total_tokens"),
            } if usage else None
        }
        return content, log

    async def finalize_generation(self, specs: ExtractedSpecs, docker_compose: str, dockerfile: str, entrypoint: str, api_logs: List[dict]) -> Dict[str, str]:
        """Save generated files and return summary."""
        generation_id, output_path = await self.output_manager.save_generation(
            docker_compose=docker_compose.strip(),
            dockerfile=dockerfile.strip(),
            entrypoint=entrypoint.strip(),
            api_logs=api_logs,
        )

        return {
            "docker_compose": docker_compose.strip(),
            "dockerfile": dockerfile.strip(),
            "entrypoint": entrypoint.strip(),
            "generation_id": generation_id,
            "output_path": str(output_path),
            "challenge_path": f"generated/{generation_id}",
        }



# Global generator instance
_generator_instance: Optional[FileGenerator] = None


def get_generator(output_manager: OutputManager) -> FileGenerator:
    """Get or create the global generator instance.
    
    Args:
        output_manager: OutputManager instance for file operations
        
    Returns:
        FileGenerator instance
    """
    global _generator_instance
    if _generator_instance is None:
        _generator_instance = FileGenerator(output_manager)
    return _generator_instance
