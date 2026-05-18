"""LangChain prompt parser for extracting CTF challenge specifications."""

import logging
from typing import Optional
import json
import yaml
from pathlib import Path
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from app.utils.prompt_loader import load_prompts
from pydantic import ValidationError

from app.core.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_API_ENDPOINT,
    OPENROUTER_MODEL,
    GENERATION_TIMEOUT,
    PARSER_MAX_TOKENS,
)
from app.models import ExtractedSpecs

logger = logging.getLogger(__name__)





class PromptParser:
    """Parser for extracting CTF challenge specifications from natural language prompts."""

    def __init__(self):
        """Initialize the LangChain parser with OpenRouter configuration."""
        self.llm = ChatOpenAI(
            model=OPENROUTER_MODEL,
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_API_ENDPOINT,
            temperature=0.1,
            max_tokens=PARSER_MAX_TOKENS,
            timeout=GENERATION_TIMEOUT,
        )

        # Load prompts from YAML
        prompts = load_prompts()
        parser_config = prompts["parser"]

        # Create the parsing prompt template
        self.prompt_template = PromptTemplate(
            input_variables=parser_config["variables"],
            template=parser_config["template"],
        )

        self.output_parser = JsonOutputParser(pydantic_object=ExtractedSpecs)

    def parse(self, prompt: str) -> ExtractedSpecs:
        """
        Parse a natural language prompt and extract CTF challenge specifications.

        Args:
            prompt: Natural language challenge description

        Returns:
            ExtractedSpecs containing challenge_name, description, ports, and base_image

        Raises:
            ValueError: If parsing fails or returned data is invalid
            TimeoutError: If the operation exceeds the timeout
        """
        try:
            logger.info(f"Parsing prompt: {prompt[:100]}...")

            # Create the chain
            chain = self.prompt_template | self.llm

            # Invoke the chain
            response = chain.invoke({"user_prompt": prompt})

            # Extract the content from the response
            if hasattr(response, "content"):
                content = response.content
            else:
                content = str(response)

            logger.debug(f"LLM response: {content}")

            # Parse the JSON response
            try:
                parsed_data = json.loads(content)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {content}")
                raise ValueError(f"Invalid JSON response from LLM: {str(e)}")

            # Validate against ExtractedSpecs model
            specs = ExtractedSpecs(**parsed_data)

            logger.info(
                f"Successfully parsed specs: {specs.challenge_name} with ports {specs.ports}"
            )
            return specs

        except TimeoutError as e:
            logger.error(f"Parser timeout: {str(e)}")
            raise TimeoutError(f"Prompt parsing exceeded {GENERATION_TIMEOUT} second timeout")
        except ValidationError as e:
            logger.error(f"Validation error: {str(e)}")
            raise ValueError(f"Invalid specifications extracted: {str(e)}")
        except Exception as e:
            logger.error(f"Parsing error: {str(e)}", exc_info=True)
            raise ValueError(f"Failed to parse prompt: {str(e)}")


# Global parser instance
_parser_instance: Optional[PromptParser] = None


def get_parser() -> PromptParser:
    """Get or create the global parser instance."""
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = PromptParser()
    return _parser_instance
