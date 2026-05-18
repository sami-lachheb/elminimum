# Generation & Build Pipeline

The system transforms natural language prompts into running Docker containers through a multi-stage pipeline involving the Agent and the Lab Service.

## 1. Generation Pipeline (Agent)
The Agent uses a two-stage LLM process:

### Stage A: Parsing
- **Model**: `qwen/qwen-3-coder` (via OpenRouter).
- **Task**: Extract structured JSON from the user's natural language description.
- **Fields**: `challenge_name`, `category`, `description`, `difficulty`, `base_image`, `ports`, `environment`.

### Stage B: File Generation
- **Task**: Generate code based on the parsed specs.
- **Outputs**:
    - `Dockerfile`: Multi-stage build with non-root user enforcement (where compatible).
    - `docker-compose.yml`: Standard service definition for local testing.
    - `entrypoint.sh`: Initialization script with flag injection logic.

## 2. Shared Volume Contract
The Agent writes files to:
`/challenges/generated/{generation_id}/`

This directory is shared with:
- **Lab Service**: Reads these files to build images and deploy.
- **AI Frontend**: Displays these files to the user for download/review.

## 3. Build Pipeline (Lab Service)
Once files are generated, the user triggers the **Build** process via the frontend:

1.  **Build Request**: The frontend calls `POST /api/v1/build` in the Lab Service.
2.  **Docker Build**: Lab Service runs `docker build` using the generated `Dockerfile`.
3.  **Image Naming**: Images are tagged as `agent-challenge-{gen_id}:latest`.
4.  **Metadata Extraction**: 
    - The Lab Service inspects the built image (Labels/Expose/Env).
    - It generates a `metadata.json` file in the same directory, making it compatible with the standard Epic 3 orchestrator.
5.  **State Update**: The `scenario_metadata` record in CTFd is updated to mark `is_built: true`.

## 4. Deployment Logic
After a successful build, the frontend initiates deployment via the Lab Service. This ensures the AI-generated challenge is runnable for verification.

### Interaction Flow:
1.  **Deployment Request**: Frontend sends `POST /api/v1/deploy` to `http://localhost:8300`.
    - **Payload**: A `ChallengeRuntimeSpec` constructed from the newly created `metadata.json`.
2.  **Container Lifecycle**: 
    - Lab Service pulls the `agent-challenge-{gen_id}:latest` image.
    - Creates an isolated bridge network.
    - Starts the container with the resource limits defined in the metadata.
3.  **Status Polling**: The frontend uses `GET /api/v1/status/{instance_id}` every 3 seconds.
    - Displays "Running" once the container is healthy.
    - Provides the **Access URL** (e.g., `http://localhost:port`) to the user.
4.  **Termination**: The user can stop the test lab via `POST /api/v1/terminate/{instance_id}`, which removes the container and network.
