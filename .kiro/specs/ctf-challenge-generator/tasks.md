# Implementation Plan: CTF Challenge Generator

## Overview

Implement a containerized web application with React frontend and FastAPI backend that generates CTF deployment files (docker-compose.yml, Dockerfile, entrypoint.sh) from natural language prompts using LangChain + OpenRouter.

## Tasks

- [x] 1. Set up project structure and Docker configuration
  - Create directory structure: `frontend/`, `agent/app/`
  - Create `docker-compose.yml` with frontend and agent services
  - Create `agent/Dockerfile` with Python 3.11-slim base image
  - Create `frontend/Dockerfile` with Node 24-alpine base image
  - Configure volume mounts for hot-reloading
  - Configure network and port mappings (frontend:8401, agent:8400)
  - Add `env.agent` file for `OPENROUTER_API_KEY` environment variable
  - Create minimal React structure: `public/index.html`, `src/index.js`, `src/App.js`
  - Update dependencies: React 19.2.0, `langchain==1.0.0`, `langchain-openai>=1.2.1,<2.0.0`
  - Fix LangChain 1.0 imports: use `langchain_core.prompts`, `langchain_core.output_parsers`
  - Verify all containers start: `docker-compose up -d`
  - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7_

- [x] 2. Implement agent core structure
  - [x] 2.1 Create FastAPI application and data models
    - Implement `agent/app/main.py` with FastAPI app initialization on port 8400
    - Implement `agent/app/models.py` with Pydantic models (GenerationRequest, GenerationResponse, ErrorResponse, ExtractedSpecs, ValidationResult)
    - Implement `agent/app/config.py` for OpenRouter API key configuration
    - Add CORS middleware configuration
    - Test inside container: `docker-compose exec agent python3 -m pytest agent/tests/test_main.py`
    - _Requirements: 8.1, 8.2, 8.4_
  
  - [x] 2.2 Implement health check endpoint
    - Add `GET /health` endpoint returning `{"status": "healthy"}`
    - Test inside container: `docker-compose exec agent curl http://localhost:8400/health`
    - _Requirements: 8.3_

- [x] 3. Implement LangChain + OpenRouter integration
  - [x] 3.1 Create prompt parser
    - Implement `agent/app/parser.py` with LangChain parser using qwen/qwen-3-coder
    - Configure OpenRouter client with API endpoint and authentication via `ChatOpenAI` from `langchain_openai`
    - Use `langchain_core.prompts.PromptTemplate` and `langchain_core.output_parsers.JsonOutputParser`
    - Create parsing prompt template to extract challenge_name, description, ports, base_image
    - Use `qwen/qwen-3-coder` model with temperature 0.1
    - Set timeout to 30 seconds
    - Test inside container: `docker-compose exec agent python3 -m pytest agent/tests/test_parser.py`
    - _Requirements: 5.1, 5.2, 5.3, 5.5_
  
  - [x] 3.2 Create file generator
    - Implement `agent/app/generator.py` with LangChain generator using qwen/qwen-3-coder
    - Use `langchain_core.prompts.PromptTemplate` for generation templates
    - Create generation prompt templates for docker-compose.yml, Dockerfile, entrypoint.sh
    - Use `qwen/qwen-3-coder` model with temperature 0.2
    - Configure max tokens: 2000 per file
    - Return all three files as structured output
    - Test inside container: `docker-compose exec agent python3 -m pytest agent/tests/test_generator.py`
    - _Requirements: 2.1, 3.1, 4.1, 5.2, 5.5_

- [x] 4. Implement syntax validators
  - Implement `agent/app/validators.py` with three validation functions using Python3
  - Create `validate_docker_compose()` for YAML syntax validation
  - Create `validate_dockerfile()` for Dockerfile instruction validation
  - Create `validate_entrypoint()` for shell script shebang and syntax validation
  - Return ValidationResult with is_valid, error_message, file_type
  - Test inside container: `docker-compose exec agent python3 -m pytest agent/tests/test_validators.py`
  - _Requirements: 11.1, 11.2, 11.3, 11.4_

- [ ] 5. Implement generation endpoint with error handling
  - [x] 5.1 Create POST /generate endpoint
    - Validate request payload (non-empty prompt)
    - Call parser to extract specs
    - Call generator to create three files
    - Run syntax validators on all three files
    - Return GenerationResponse with all three files
    - Test inside container: `docker-compose exec agent python3 -m pytest agent/tests/test_generate_endpoint.py`
    - _Requirements: 1.2, 1.4, 2.1, 3.1, 4.1, 6.1_
  
  - [x] 5.2 Add error handling and logging
    - Handle empty prompt validation (HTTP 400)
    - Handle LangChain failures (HTTP 500)
    - Handle syntax validation failures (HTTP 500)
    - Handle timeout errors (HTTP 500)
    - Log all errors with timestamp and request details
    - Test inside container: `docker-compose exec agent python3 -m pytest agent/tests/test_error_handling.py`
    - _Requirements: 5.4, 7.1, 7.2, 7.3, 7.4, 7.5, 11.4_

- [x] 6. Checkpoint - Ensure agent tests pass
  - Run tests inside container: `docker-compose exec agent pytest`
  - Ensure all tests pass, ask the user if questions arise.
  - Do NOT run tests on host machine

- [ ] 7. Implement React frontend structure
  - [x] 7.1 Create frontend components
    - Implement `frontend/src/components/PromptBox.jsx` with single text area
    - Implement `frontend/src/components/GenerateButton.jsx` with submit button
    - Implement `frontend/src/components/FileDownloads.jsx` with three download buttons
    - Implement `frontend/src/components/StatusDisplay.jsx` for loading/error/success states
    - Test inside container: `docker-compose exec frontend npm test -- --run`
    - _Requirements: 1.1, 6.2, 9.1, 9.3, 9.4_
  
  - [x] 7.2 Create API client and main app
    - Implement `frontend/src/services/api.js` with POST /generate client (agent on port 8400)
    - Define JavaScript data structures (GenerationRequest, GenerationResponse, ErrorResponse)
    - Implement `frontend/src/App.jsx` integrating all components
    - Test inside container: `docker-compose exec frontend npm test -- --run`
    - _Requirements: 1.4, 8.2_

- [x] 8. Implement frontend validation and interactions
  - Add client-side validation for empty/whitespace prompts
  - Display error message when validation fails
  - Show loading indicator during generation
  - Display error messages from API responses
  - Trigger file downloads with correct filenames on button clicks
  - Test inside container: `docker-compose exec frontend npm test -- --run`
  - _Requirements: 1.2, 1.3, 6.3, 7.4, 9.3, 9.4_

- [x] 9. Wire components and test end-to-end
  - Verify react connects to agent via CORS
  - Test complete flow: prompt → generation → download
  - Verify all three files download with correct content
  - Test error scenarios (empty prompt, generation failure, syntax errors)
  - Run end-to-end tests inside containers
  - _Requirements: 8.2, 8.4_

- [ ] 10. Final checkpoint - Ensure all tests pass
  - Run agent tests inside container: `docker-compose exec agent pytest`
  - Run React tests inside container: `docker-compose exec frontend npm test -- --run`
  - Ensure all tests pass, ask the user if questions arise.
  - Do NOT run tests on host machine

## Notes

- All code uses JavaScript (frontend) and Python (agent) as specified in design
- LangChain uses OpenRouter exclusively for LLM calls with qwen/qwen-3-coder model
- No host venv required - all dependencies in containers
- Volume mounts enable hot-reloading during development
- Each task references specific requirements for traceability
- **Python3 required for agent service** - all Python code uses Python 3.x
- **Tests run inside containers only** - no host environment testing. Use `docker-compose exec agent pytest` for testing
- All testing must be executed within the containerized environment
