# Requirements Document

## Introduction

The CTF Challenge Generator is a web application that automates the creation of Capture The Flag (CTF) challenge deployment files. The system generates three essential files (docker-compose.yml, Dockerfile, and entrypoint.sh) based on natural language descriptions provided by users, enabling rapid CTF challenge infrastructure setup. The application follows a microservice architecture with a FastAPI backend and React frontend, utilizing LangChain with OpenRouter for intelligent prompt parsing and file generation.

## Glossary

- **CTF_Generator**: The backend service responsible for generating CTF challenge files using LangChain
- **API_Service**: The FastAPI microservice that handles HTTP requests and orchestrates file generation
- **Frontend_Client**: The React-based user interface for interacting with the system
- **Challenge_Files**: The set of three files (docker-compose.yml, Dockerfile, entrypoint.sh) required for CTF challenge deployment
- **Generation_Request**: User input containing a natural language description of the challenge specifications
- **LangChain_Engine**: The LangChain integration component that processes natural language prompts and orchestrates generation logic with OpenRouter
- **OpenRouter**: The LLM provider service used by LangChain_Engine for natural language processing and file generation
- **Application_Stack**: The complete deployment environment including API_Service and Frontend_Client containers
- **Container_Orchestrator**: Docker Compose configuration that manages the Application_Stack lifecycle

## Requirements

### Requirement 1: Accept Challenge Specifications

**User Story:** As a CTF organizer, I want to describe my challenge in natural language through a single prompt box, so that I can generate deployment files conversationally without filling structured forms.

#### Acceptance Criteria

1. THE Frontend_Client SHALL provide a single text area (prompt box) for natural language challenge descriptions
2. WHEN a user submits a Generation_Request, THE Frontend_Client SHALL validate that the prompt field contains a non-empty value
3. WHEN validation fails, THE Frontend_Client SHALL display an error message indicating that a challenge description is required
4. THE Frontend_Client SHALL send the Generation_Request containing only the natural language prompt to the API_Service as a JSON payload

### Requirement 2: Generate Docker Compose File

**User Story:** As a CTF organizer, I want the system to generate a valid docker-compose.yml file, so that I can deploy the challenge with proper service orchestration.

#### Acceptance Criteria

1. WHEN the API_Service receives a valid Generation_Request, THE CTF_Generator SHALL produce a docker-compose.yml file containing service definitions
2. THE CTF_Generator SHALL include port mappings specified in the Generation_Request within the docker-compose.yml file
3. THE CTF_Generator SHALL include volume mount configurations for challenge data within the docker-compose.yml file
4. THE CTF_Generator SHALL generate syntactically valid YAML conforming to Docker Compose specification version 3.8 or higher

### Requirement 3: Generate Dockerfile

**User Story:** As a CTF organizer, I want the system to generate a Dockerfile, so that I can build a containerized challenge environment.

#### Acceptance Criteria

1. WHEN the API_Service receives a valid Generation_Request, THE CTF_Generator SHALL produce a Dockerfile with the specified base image
2. THE CTF_Generator SHALL include COPY instructions for challenge files within the Dockerfile
3. THE CTF_Generator SHALL include EXPOSE instructions for the specified ports within the Dockerfile
4. THE CTF_Generator SHALL include CMD or ENTRYPOINT instructions referencing the entrypoint script within the Dockerfile
5. THE CTF_Generator SHALL generate syntactically valid Dockerfile instructions

### Requirement 4: Generate Entrypoint Script

**User Story:** As a CTF organizer, I want the system to generate an entrypoint.sh script, so that the challenge container initializes correctly.

#### Acceptance Criteria

1. WHEN the API_Service receives a valid Generation_Request, THE CTF_Generator SHALL produce an entrypoint.sh file with executable permissions notation
2. THE CTF_Generator SHALL include a valid shebang line at the beginning of the entrypoint.sh file
3. THE CTF_Generator SHALL include startup commands for the challenge service within the entrypoint.sh file
4. THE CTF_Generator SHALL generate syntactically valid shell script syntax

### Requirement 5: Integrate LangChain with OpenRouter for File Generation

**User Story:** As a system administrator, I want LangChain with OpenRouter to power the file generation logic, so that the system can parse natural language prompts and produce contextually appropriate configuration files.

#### Acceptance Criteria

1. THE LangChain_Engine SHALL parse the natural language prompt to extract challenge specifications including challenge name, ports, base image, and requirements
2. WHEN generating Challenge_Files, THE CTF_Generator SHALL invoke the LangChain_Engine with OpenRouter as the LLM provider
3. THE LangChain_Engine SHALL return generated file content to the CTF_Generator within 30 seconds
4. IF the LangChain_Engine fails to parse the prompt or generate content, THEN THE API_Service SHALL return an error response with status code 500
5. THE LangChain_Engine SHALL use OpenRouter API endpoints for all LLM invocations

### Requirement 6: Provide File Download Capability

**User Story:** As a CTF organizer, I want to download the generated files, so that I can deploy the challenge infrastructure.

#### Acceptance Criteria

1. WHEN file generation completes successfully, THE API_Service SHALL return all three Challenge_Files in the response
2. THE Frontend_Client SHALL provide download buttons for each of the three Challenge_Files
3. WHEN a user clicks a download button, THE Frontend_Client SHALL trigger a file download with the correct filename and content
4. THE API_Service SHALL set appropriate Content-Type headers for each file type in the response

### Requirement 7: Handle Generation Errors

**User Story:** As a CTF organizer, I want clear error messages when generation fails, so that I can correct issues and retry.

#### Acceptance Criteria

1. IF the LangChain_Engine produces invalid YAML syntax, THEN THE API_Service SHALL return an error response with a descriptive message
2. IF the LangChain_Engine produces invalid Dockerfile syntax, THEN THE API_Service SHALL return an error response with a descriptive message
3. IF the LangChain_Engine produces invalid shell script syntax, THEN THE API_Service SHALL return an error response with a descriptive message
4. WHEN the API_Service returns an error response, THE Frontend_Client SHALL display the error message to the user
5. THE API_Service SHALL log all generation errors with timestamp and request details

### Requirement 8: Implement Microservice Architecture

**User Story:** As a system architect, I want the application to follow microservice principles, so that components remain decoupled and independently deployable.

#### Acceptance Criteria

1. THE API_Service SHALL operate as an independent service with its own process and port binding
2. THE Frontend_Client SHALL communicate with the API_Service exclusively through HTTP REST endpoints
3. THE API_Service SHALL expose a health check endpoint at /health that returns status code 200
4. THE API_Service SHALL implement CORS configuration to allow requests from the Frontend_Client origin

### Requirement 9: Provide Minimalistic User Interface

**User Story:** As a CTF organizer, I want a clean and simple interface with a single prompt box, so that I can describe my challenge naturally in conversational language.

#### Acceptance Criteria

1. THE Frontend_Client SHALL display a single-page interface containing one text area (prompt box) for natural language input and a generate button
2. THE Frontend_Client SHALL use a minimal color palette with no more than three primary colors
3. THE Frontend_Client SHALL display loading indicators while generation is in progress
4. WHEN generation completes, THE Frontend_Client SHALL display success confirmation with download options for the three generated files

### Requirement 10: Containerize Application Stack

**User Story:** As a developer, I want the entire application containerized, so that I can run the system without managing Python virtual environments or Node.js dependencies manually.

#### Acceptance Criteria

1. THE Application_Stack SHALL include a Dockerfile for the API_Service that installs all Python dependencies
2. THE Application_Stack SHALL include a Dockerfile for the Frontend_Client that installs all Node.js dependencies
3. THE Container_Orchestrator SHALL define services for both API_Service and Frontend_Client with appropriate port mappings
4. WHEN a developer runs the Container_Orchestrator, THE Application_Stack SHALL start both services without requiring pre-installed Python or Node.js environments
5. THE Container_Orchestrator SHALL configure network connectivity between Frontend_Client and API_Service containers
6. THE Container_Orchestrator SHALL mount source code directories as volumes for development hot-reloading
7. THE Application_Stack SHALL NOT require virtual environment (venv) creation or activation on the host machine

### Requirement 11: Validate Generated File Syntax

**User Story:** As a CTF organizer, I want assurance that generated files are syntactically correct, so that deployment succeeds without manual fixes.

#### Acceptance Criteria

1. WHEN the CTF_Generator produces a docker-compose.yml file, THE API_Service SHALL validate YAML syntax before returning the response
2. WHEN the CTF_Generator produces a Dockerfile, THE API_Service SHALL validate that all instructions follow Dockerfile syntax rules
3. WHEN the CTF_Generator produces an entrypoint.sh file, THE API_Service SHALL validate that the script contains a valid shebang line
4. IF any validation fails, THEN THE API_Service SHALL return an error response and SHALL NOT return invalid files to the user
