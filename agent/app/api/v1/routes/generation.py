"""Generation API routes."""

from fastapi import APIRouter, HTTPException, Depends
import logging
import uuid
from pathlib import Path

from app.models import GenerationRequest, GenerationResponse
from app.services.parser import get_parser
from app.services.generator import get_generator
from app.services.output_manager import OutputManager
from app.services.ctfd_client import CTFdClient, CTFdAPIError
from app.core.config import OUTPUT_DIRECTORY, CTFD_BASE_URL, CTFD_API_TOKEN

logger = logging.getLogger(__name__)

router = APIRouter()


def get_output_manager() -> OutputManager:
    """Factory function for OutputManager dependency injection."""
    return OutputManager(output_directory=OUTPUT_DIRECTORY)


def get_ctfd_client() -> CTFdClient:
    """Factory function for CTFdClient dependency injection."""
    return CTFdClient(base_url=CTFD_BASE_URL, api_token=CTFD_API_TOKEN)


@router.post("/generate", response_model=GenerationResponse)
async def generate_files(
    request: GenerationRequest,
    output_manager: OutputManager = Depends(get_output_manager),
    ctfd_client: CTFdClient = Depends(get_ctfd_client)
):
    """
    Generate CTF challenge deployment files from natural language prompt.

    Args:
        request: GenerationRequest containing the natural language prompt
        output_manager: OutputManager instance (injected)
        ctfd_client: CTFdClient instance (injected)

    Returns:
        GenerationResponse with docker-compose.yml, Dockerfile, entrypoint.sh,
        generation_id, challenge_id, and output_path

    Raises:
        HTTPException: For validation, generation, or syntax errors
    """
    request_id = str(uuid.uuid4())

    try:
        # Validate prompt is not empty or whitespace
        if not request.prompt or not request.prompt.strip():
            logger.warning(f"[{request_id}] Validation error: empty prompt")
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "validation_error",
                    "details": "Prompt is required and cannot be empty"
                }
            )

        logger.info(f"[{request_id}] Generation request received. Prompt length: {len(request.prompt)}")

        # Parse the prompt to extract specifications
        parser = get_parser()
        specs = parser.parse(request.prompt)
        
        # Override any parsed flag with a secure, randomized UUID flag (Tweak 2 & 7 safety specs)
        specs.flag = f"FLAG{{{uuid.uuid4().hex[:16]}}}"
        logger.info(f"[{request_id}] Extracted specs: {specs.challenge_name}. Overrode/Generated secure random flag: {specs.flag}")

        # Generate the three files (now async with file writing)
        generator = get_generator(output_manager)
        files = await generator.generate(specs)
        logger.info(
            f"[{request_id}] [{files['generation_id']}] Successfully generated all files"
        )

        # Create CTFd challenge record
        try:
            # Map difficulty to point value
            difficulty_values = {"easy": 100, "medium": 200, "hard": 300}
            value = difficulty_values.get(specs.difficulty.lower(), 100)
            
            challenge_data = ctfd_client.create_challenge(
                name=specs.challenge_name,
                description=specs.description,
                category=specs.category,
                value=value,
                challenge_type="standard",
                state="visible"
            )
            challenge_id = challenge_data['id']
            logger.info(f"[{request_id}] [{files['generation_id']}] Created CTFd challenge (ID: {challenge_id})")
            
            # Create scenario_metadata record
            try:
                ctfd_client.create_scenario_metadata(
                    challenge_id=challenge_id,
                    extended_metadata={
                        "source": "ai-generated",
                        "generation_id": files['generation_id'],
                        "challenge_path": files['challenge_path'],
                        "is_built": False,
                        "metadata_path": files['challenge_path']  # Just the directory path, not including metadata.json
                    }
                )
                logger.info(f"[{request_id}] [{files['generation_id']}] Created scenario_metadata for challenge {challenge_id}")
            except CTFdAPIError as e:
                logger.error(f"[{request_id}] Failed to create scenario_metadata: {e}")
                # Don't fail - challenge is already created
            
            # Create flag record
            flag_content = specs.flag
            if not flag_content:
                # Fallback: Generate a random flag if LLM didn't provide one
                import secrets
                suffix = secrets.token_hex(4)
                flag_content = f"FLAG{{gen_{suffix}}}"
                logger.warning(f"[{request_id}] [{files['generation_id']}] No flag in specs, using fallback: {flag_content}")

            try:
                ctfd_client.create_flag(
                    challenge_id=challenge_id,
                    content=flag_content,
                    flag_type="static"
                )
                logger.info(f"[{request_id}] [{files['generation_id']}] Created flag for challenge {challenge_id}")
            except CTFdAPIError as e:
                    logger.error(f"[{request_id}] Failed to create flag: {e}")
                    # Don't fail - challenge and metadata are already created
            
        except CTFdAPIError as e:
            logger.error(f"[{request_id}] Failed to create CTFd challenge: {e}")
            # Don't fail the entire request - files are already generated
            challenge_id = None

        logger.info(f"[{request_id}] [{files['generation_id']}] ✓ Generation successful! Your files are ready at {files['output_path']}. Challenge ID: {challenge_id}")

        # Return the generated files with metadata
        return GenerationResponse(
            docker_compose=files["docker_compose"],
            dockerfile=files["dockerfile"],
            entrypoint=files["entrypoint"],
            generation_id=files["generation_id"],
            output_path=files["output_path"],
            challenge_path=files["challenge_path"],
            challenge_id=challenge_id,
            challenge_name=specs.challenge_name,
        )

    except HTTPException:
        raise
    except PermissionError as e:
        logger.error(f"[{request_id}] Filesystem permission error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "filesystem_error",
                "details": f"Permission denied: {str(e)}"
            }
        )
    except OSError as e:
        logger.error(f"[{request_id}] Filesystem error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "filesystem_error",
                "details": f"Filesystem error: {str(e)}"
            }
        )
    except Exception as e:
        logger.error(f"[{request_id}] Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "generation_error",
                "details": "An unexpected error occurred during file generation"
            }
        )


@router.get("/generations")
async def list_generations(
    output_manager: OutputManager = Depends(get_output_manager)
):
    """
    List all available generations sorted by creation time.

    Args:
        output_manager: OutputManager instance (injected)

    Returns:
        JSON with generations list containing generation_id, created_at, path
        Sorted by created_at (newest first)
    """
    try:
        generations = await output_manager.list_generations()
        return {"generations": generations}
    except Exception as e:
        logger.error(f"Error listing generations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "filesystem_error",
                "details": "Failed to list generations"
            }
        )
