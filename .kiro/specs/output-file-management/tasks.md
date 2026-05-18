# Implementation Plan: Output File Management

## Overview

Implement structured file organization for CTF challenge generations. Each generation receives a unique 8-character hex ID and files are stored in subdirectories. The implementation follows a layered architecture: Tools (atomic utilities) → Services (orchestration) → API (endpoints).

## Tasks

- [x] 1. Create file writer tools infrastructure
  - Create `agent/app/tools/infrastructure/` directory structure
  - Create `agent/app/tools/infrastructure/__init__.py`
  - Create `agent/app/tools/infrastructure/file_writer.py`
  - Implement `generate_id()` function: returns 8-char hex string using `secrets.token_hex(4)`
  - Implement `create_directory(path, permissions=0o755)` function: creates directory with parents, sets permissions
  - Implement `write_file(path, content, permissions=0o644)` function: writes content to file, sets permissions
  - All functions should be synchronous, stateless utilities
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 3.3, 4.1, 4.2, 4.3, 4.4, 4.5, 9.1, 9.2, 9.3_

- [x] 2. Add output directory configuration
  - Update `agent/app/core/config.py` to add `OUTPUT_DIRECTORY` setting
  - Read from environment variable `OUTPUT_DIRECTORY` with default `./output`
  - Add startup validation: create directory if missing, verify writable
  - Raise `RuntimeError` with descriptive message if directory not writable
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 6.1_

- [x] 3. Implement output manager service
  - Create `agent/app/services/output_manager.py`
  - Implement `OutputManager` class with `__init__(output_directory: Path)`
  - Implement `save_generation(docker_compose, dockerfile, entrypoint, max_retries=3)` method
  - Logic: generate ID → check collision → retry if exists (max 3) → create directory → write 3 files → return (generation_id, output_path)
  - Implement collision retry: if directory exists, generate new ID and retry
  - Raise `RuntimeError` if max retries exceeded
  - Propagate filesystem errors (PermissionError, OSError) without catching
  - Implement `list_generations()` method: scan output directory, return list of dicts with generation_id, created_at, path
  - Sort by created_at descending (newest first)
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 4.4, 4.6, 4.7, 6.1, 6.2, 6.3, 7.1, 7.2, 7.3, 9.4_

- [x] 4. Update generator service for async and file writing
  - Update `agent/app/services/generator.py` to accept `OutputManager` in constructor
  - Convert all LLM `invoke()` calls to `ainvoke()` for async operation
  - Add `@retry` decorator from tenacity with exponential backoff (3 attempts, 2-10s wait)
  - Retry only on `TimeoutError` and `ConnectionError`
  - Add LangSmith tracing: configure `with_config({"run_name": "ctf_file_generation"})`
  - After LLM generation, call `output_manager.save_generation()` with the three file contents
  - Return dict with: docker_compose, dockerfile, entrypoint, generation_id, output_path
  - Add tenacity to requirements.txt: `tenacity==8.2.3`
  - Add langsmith to requirements.txt: `langsmith==0.1.0`
  - _Requirements: 4.6, 8.1, 8.2, 9.5_

- [x] 5. Update API response models
  - Update `agent/app/models/schemas.py` to add fields to `GenerationResponse`
  - Add `generation_id: str` field with description "8-character hexadecimal generation ID"
  - Add `output_path: str` field with description "Filesystem path to generation directory"
  - Keep existing fields: docker_compose, dockerfile, entrypoint
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 8.3, 8.4_

- [x] 6. Update generation API endpoint
  - Update `agent/app/api/v1/routes/generation.py` POST /generate endpoint
  - Inject `OutputManager` via dependency injection (create `get_output_manager()` factory)
  - Pass `OutputManager` to generator constructor
  - Update endpoint to be async: `async def generate_files(...)`
  - Use `await generator.generate(specs)` for async invocation
  - Return updated `GenerationResponse` with all 5 fields
  - Add error logging for filesystem errors with generation_id
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 6.4, 8.1, 8.2, 8.3, 8.4_

- [x] 7. Add list generations API endpoint
  - Add GET /generations endpoint to `agent/app/api/v1/routes/generation.py`
  - Inject `OutputManager` via dependency injection
  - Call `output_manager.list_generations()` and return as JSON
  - Response format: `{"generations": [{"generation_id": "...", "created_at": "...", "path": "..."}]}`
  - _Requirements: 7.3, 7.4_

- [x] 8. Capture API request/response logs in generator service
  - Update `agent/app/services/generator.py` to capture LLM call metadata
  - For each LLM call (docker-compose, Dockerfile, entrypoint), capture: formatted prompt text, raw response content, timestamp, model identifier
  - Extract token counts from response metadata if available (prompt_tokens, completion_tokens, total_tokens)
  - Build log structure: list of dicts with keys: file_type, prompt_text, response_content, timestamp, model, token_counts
  - Pass log data to `output_manager.save_generation()` as optional `api_logs` parameter
  - _Requirements: 10.1, 10.2, 10.3_

- [ ] 9. Update output manager to write prompt.json
  - Update `agent/app/services/output_manager.py` `save_generation()` method signature to accept optional `api_logs` parameter
  - If `api_logs` is provided, write prompt.json to generation subdirectory using `write_file()`
  - Format: JSON array with entries containing file_type, prompt_text, response_content, timestamp, model, token_counts
  - Use try/except for prompt.json write: log errors but do NOT fail the generation operation
  - If prompt.json write fails, log error with generation_id and continue
  - _Requirements: 10.4, 10.5, 10.6, 10.7, 10.8, 10.9, 10.10_

- [x] 10. Checkpoint - Verify implementation compiles
  - Run `docker-compose exec agent python -m py_compile app/tools/infrastructure/file_writer.py`
  - Run `docker-compose exec agent python -m py_compile app/services/output_manager.py`
  - Run `docker-compose exec agent python -m py_compile app/services/generator.py`
  - Ensure no syntax errors, ask user if issues arise

- [ ]* 11. Write end-to-end integration test
  - Create `agent/tests/test_output_integration.py`
  - Test full workflow: POST /generate → verify response fields → verify files on disk → GET /generations → verify listing
  - Use pytest-asyncio for async test support
  - Test scenario: send generation request, extract generation_id and output_path from response
  - Verify docker-compose.yml, Dockerfile, entrypoint.sh exist at output_path
  - Verify file content matches response content
  - Verify GET /generations includes the new generation_id
  - Verify files have correct permissions (0o644)
  - Verify directory has correct permissions (0o755)
  - **Validates: Requirements 1.1, 2.1, 3.1, 3.3, 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 7.3, 7.4, 8.3**
  - **Properties: 1 (ID format), 3 (directory creation), 4 (directory permissions), 5 (all files written), 6 (file permissions), 8 (API response format), 10 (list completeness)**

- [ ] 12. Final checkpoint - Run integration test
  - Run `docker-compose exec agent pytest tests/test_output_integration.py -v`
  - Ensure test passes, ask user if failures occur
  - Verify output directory contains generated files

- [x] 13. Update frontend to display generation metadata
  - Update `frontend/src/components/StatusDisplay.jsx` to display generation_id and output_path
  - Parse generation_id and output_path from API response
  - Display generation_id in a visible format
  - Display output_path with copy-to-clipboard functionality
  - Add visual styling to make the fields prominent
  - _Requirements: 5.6, 5.7, 5.8, 8.5_

## Notes

- Task 9 is marked optional (*) per user directive for minimal testing
- Focus is on end-to-end integration test that verifies user-visible behavior
- No unit tests for individual utility functions or services
- Integration test validates: API response → filesystem state → listing endpoint
- All implementation tasks build incrementally toward working system
- Checkpoint tasks ensure compilation and test execution at key milestones
