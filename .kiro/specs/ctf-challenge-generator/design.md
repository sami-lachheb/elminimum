# Design Document: CTF Challenge Generator

## Overview

The CTF Challenge Generator automates CTF challenge deployment file creation through a conversational interface. Users describe their challenge in natural language via a single prompt box, and the system generates three deployment files: `docker-compose.yml`, `Dockerfile`, and `entrypoint.sh`.

**Architecture**: Microservice-based with React frontend, FastAPI backend, and LangChain + OpenRouter for natural language processing.

**Key Flow**: User enters natural language prompt → LangChain parses specifications → OpenRouter generates files → System validates syntax → User downloads files.

## Architecture

### Components

1. **React Frontend**: Single prompt box interface, file downloads, error display
2. **FastAPI Backend**: Request validation, LangChain orchestration, syntax validation
3. **LangChain + OpenRouter**: Natural language parsing and file generation

### Communication Flow

```
User → Prompt Box → POST /generate → LangChain Parser (OpenRouter) → Extract Specs
→ LangChain Generator (OpenRouter) → Generate 3 Files → Validate Syntax → Return JSON
→ Frontend Download Buttons
```

### Deployment

Docker Compose with two services:
- `frontend`: React dev server (port 8401) - Node 24-alpine, React 19.2
- `agent`: FastAPI + uvicorn (port 8400) - Python 3.11-slim

Both use volume mounts for hot-reloading. No host venv required.

**Dependencies**:
- Agent: `langchain==1.0.0`, `langchain-openai>=1.2.1,<2.0.0` (auto-installs compatible `openai>=2.26.0`)
- Frontend: React 19.2.0, react-dom 19.2.0

## Components and Interfaces

### Frontend Structure

```
frontend/
├── public/
│   └── index.html                 # HTML entry point
├── src/
│   ├── components/
│   │   ├── PromptBox.jsx          # Single text area for natural language input
│   │   ├── GenerateButton.jsx     # Submit button
│   │   ├── FileDownloads.jsx      # Three download buttons
│   │   └── StatusDisplay.jsx      # Loading/error/success states
│   ├── services/api.js            # Backend API client
│   ├── App.jsx                    # Main component
│   └── index.js                   # React root render
├── package.json                   # Dependencies (React 19.2)
└── Dockerfile                     # Node 24-alpine
```

**API Data Structures** (JavaScript):

```javascript
// GenerationRequest
{
  prompt: string  // Natural language challenge description
}

// GenerationResponse
{
  dockerCompose: string,
  dockerfile: string,
  entrypoint: string
}

// ErrorResponse
{
  error: string,
  details?: string
}
```

### Backend Structure

```
agent/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app initialization
│   ├── api/                       # API layer
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── routes/
│   │           ├── __init__.py
│   │           └── generation.py  # POST /generate endpoint
│   ├── services/                  # Business logic layer
│   │   ├── __init__.py
│   │   ├── parser.py              # LangChain prompt parser (OpenRouter)
│   │   ├── generator.py           # LangChain file generator (OpenRouter)
│   │   └── validators.py          # YAML/Dockerfile/shell syntax validation
│   ├── models/                    # Data models
│   │   ├── __init__.py
│   │   └── schemas.py             # Pydantic models (GenerationRequest, GenerationResponse, etc.)
│   ├── core/                      # Infrastructure & configuration
│   │   ├── __init__.py
│   │   ├── config.py              # OpenRouter API key, CORS, settings
│   │   └── prompts.yaml           # LangChain prompt templates
│   └── utils/                     # Shared utilities
│       └── __init__.py
├── tests/
│   ├── __init__.py
│   ├── api/
│   │   └── test_generation.py
│   ├── services/
│   │   ├── test_parser.py
│   │   ├── test_generator.py
│   │   └── test_validators.py
│   └── conftest.py
├── .gitignore
├── Dockerfile
└── requirements.txt
```

**LangChain 1.0 Import Structure**:
- `langchain_core.prompts.PromptTemplate` (not `langchain.prompts`)
- `langchain_core.output_parsers.JsonOutputParser` (not `langchain.output_parsers`)
- `langchain_openai.ChatOpenAI` for OpenRouter integration

**API Endpoints**:

- `POST /api/v1/generate`: Generate files from natural language prompt
  - Request: `{"prompt": "string"}`
  - Response: `{"docker_compose": "...", "dockerfile": "...", "entrypoint": "..."}`
  - Errors: 400 (validation), 500 (generation/syntax)

- `GET /health`: Health check → `{"status": "healthy"}`

### LangChain + OpenRouter Integration

**Two-Stage Pipeline**:

1. **Parser**: Extract structured specs from natural language
   - Input: User prompt
   - Output: `{challenge_name, description, ports, base_image}`
   - Model: `qwen/qwen-3-coder` via OpenRouter
   - Temperature: 0.1 (deterministic)

2. **Generator**: Create three files from extracted specs
   - Input: Structured specs
   - Output: docker-compose.yml, Dockerfile, entrypoint.sh
   - Model: `qwen/qwen-3-coder` via OpenRouter
   - Temperature: 0.2
   - Note: Generated docker-compose.yml must NOT include version field (deprecated in Docker Compose v2+)

**OpenRouter Configuration**:
- API Key: `OPENROUTER_API_KEY` environment variable (loaded from `env.agent` file)
- Endpoint: `https://openrouter.ai/api/v1`
- Timeout: 30 seconds total
- Max tokens: 1000 (parsing), 2000 per file (generation)
- Integration: Uses `ChatOpenAI` from `langchain_openai` with custom `base_url`

**Example Parsing Prompt**:
```
Extract CTF challenge specifications from: "{user_prompt}"
Return JSON: {challenge_name, description, ports[], base_image}
```

## Data Models

### Request/Response Models

```python
class GenerationRequest(BaseModel):
    prompt: str  # Natural language challenge description

class GenerationResponse(BaseModel):
    docker_compose: str
    dockerfile: str
    entrypoint: str

class ErrorResponse(BaseModel):
    error: str  # "validation_error", "generation_error", "syntax_error", "timeout_error"
    details: Optional[str] = None
```

### Internal Models

```python
class ExtractedSpecs(BaseModel):
    challenge_name: str
    description: str
    ports: List[int]
    base_image: str

class ValidationResult(BaseModel):
    is_valid: bool
    error_message: Optional[str]
    file_type: str  # "docker-compose", "dockerfile", "entrypoint"
```

## Architecture Rationale

**Layer-Based Structure**: The agent service uses a layer-based architecture suitable for a focused API with limited domains. As the system scales, feature-based organization can be adopted.

**API Versioning**: The `/api/v1/` prefix enables future API evolution without breaking existing clients.

**Separation of Concerns**:
- **API Layer** (`api/v1/routes/`): HTTP request/response handling only
- **Service Layer** (`services/`): Business logic, LangChain orchestration, workflow coordination
- **Models Layer** (`models/`): Data validation and serialization
- **Core Layer** (`core/`): Configuration, infrastructure, prompt templates


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Prompt Validation

*For any* prompt submission where the prompt field is empty or contains only whitespace, the frontend SHALL prevent form submission and display an error message.

**Validates: Requirements 1.2, 1.3**

### Property 2: Request Payload Structure

*For any* valid prompt submission, the frontend SHALL send a JSON payload containing a "prompt" field with the user's natural language input.

**Validates: Requirements 1.4**

### Property 3: File Generation Completeness

*For any* valid generation request, the API SHALL return exactly three files (docker-compose.yml, Dockerfile, entrypoint.sh), each with non-empty content.

**Validates: Requirements 2.1, 3.1, 4.1, 6.1**

### Property 4: Docker Compose Validity

*For any* generated docker-compose.yml file, it SHALL be syntactically valid YAML and SHALL contain service definitions with port mappings and volume configurations. The file SHALL NOT include a deprecated version field.

**Validates: Requirements 2.2, 2.3, 2.4, 11.1**

### Property 5: Dockerfile Validity

*For any* generated Dockerfile, it SHALL contain a FROM instruction, COPY instructions, EXPOSE instructions, and CMD or ENTRYPOINT instructions, and SHALL be syntactically valid.

**Validates: Requirements 3.2, 3.3, 3.4, 3.5, 11.2**

### Property 6: Entrypoint Script Validity

*For any* generated entrypoint.sh file, it SHALL begin with a valid shebang line, contain startup commands, and be syntactically valid shell script.

**Validates: Requirements 4.2, 4.3, 4.4, 11.3**

### Property 7: OpenRouter Integration

*For any* generation request, the LangChain engine SHALL use OpenRouter as the LLM provider for both parsing and generation stages.

**Validates: Requirements 5.2, 5.5**

### Property 8: Generation Timeout

*For any* generation request, the system SHALL complete within 30 seconds or return a timeout error.

**Validates: Requirements 5.3**

### Property 9: Generation Error Handling

*For any* LangChain generation failure, the API SHALL return an error response with HTTP status 500 and descriptive error message.

**Validates: Requirements 5.4, 7.4**

### Property 10: File Download Availability

*For any* successful generation, the frontend SHALL display three download buttons, one for each generated file.

**Validates: Requirements 6.2**

### Property 11: Download Correctness

*For any* download button click, the frontend SHALL trigger a file download with correct filename and matching content.

**Validates: Requirements 6.3**

### Property 12: Syntax Validation Enforcement

*For any* generated file with invalid syntax, the API SHALL return an error response and SHALL NOT include the invalid file in the response.

**Validates: Requirements 7.1, 7.2, 7.3, 11.4**

### Property 13: Error Logging

*For any* generation error, the API SHALL create a log entry with timestamp and request details.

**Validates: Requirements 7.5**

### Property 14: CORS Configuration

*For any* request from the frontend origin, the API SHALL include appropriate CORS headers in the response.

**Validates: Requirements 8.4**

### Property 15: Loading State Display

*For any* generation request in progress, the frontend SHALL display a loading indicator.

**Validates: Requirements 9.3**

### Property 16: Success Confirmation

*For any* successful generation, the frontend SHALL display success confirmation with download options.

**Validates: Requirements 9.4**

## Error Handling

### Error Types

**HTTP 400 - Validation Error**:
- Empty prompt field
- Response: `{"error": "validation_error", "details": "Prompt is required"}`

**HTTP 500 - Generation Error**:
- OpenRouter API failure, timeout (>30s), or LangChain error
- Response: `{"error": "generation_error", "details": "<specific error>"}`

**HTTP 500 - Syntax Error**:
- Generated file fails YAML/Dockerfile/shell validation
- Response: `{"error": "syntax_error", "details": "<file type> validation failed"}`
- No partial files returned

### Logging

All errors logged with:
- Timestamp
- Request ID (UUID)
- Error type and details
- User prompt (truncated if >200 chars)

Log levels: INFO (success), WARNING (validation), ERROR (generation/syntax), CRITICAL (unhandled exceptions)

## Testing Strategy

### Dual Testing Approach

The CTF Challenge Generator requires both unit testing and property-based testing for comprehensive coverage:

- **Unit tests**: Verify specific examples, edge cases, and integration points
- **Property tests**: Verify universal properties across randomized inputs

This dual approach ensures both concrete correctness (unit tests) and general correctness across the input space (property tests).

### Unit Testing

**Agent Unit Tests** (pytest):

```python
def test_health_endpoint():
    assert client.get("/health").status_code == 200

def test_empty_prompt_rejected():
    response = client.post("/generate", json={"prompt": ""})
    assert response.status_code == 400

def test_yaml_validator_rejects_invalid_syntax():
    result = validate_docker_compose("invalid: yaml\n  bad indent")
    assert not result.is_valid
```

**Frontend Unit Tests** (Jest + React Testing Library):

```javascript
test('displays error for empty prompt', () => {
  render(<App />);
  fireEvent.click(screen.getByRole('button', { name: /generate/i }));
  expect(screen.getByText(/prompt is required/i)).toBeInTheDocument();
});
```

### Property-Based Testing

**Property Testing Library**: Hypothesis (Python) for backend tests

**Configuration**: Minimum 100 iterations per property test

**Agent Property Tests**:

```python
from hypothesis import given, strategies as st

@given(st.text(min_size=1, max_size=500))
@settings(max_examples=100)
def test_property_3_file_generation_completeness(prompt):
    """
    Feature: ctf-challenge-generator, Property 3: For any valid generation 
    request, the API SHALL return exactly three files with non-empty content.
    """
    response = client.post("/generate", json={"prompt": prompt})
    if response.status_code == 200:
        data = response.json()
        assert "docker_compose" in data and len(data["docker_compose"]) > 0
        assert "dockerfile" in data and len(data["dockerfile"]) > 0
        assert "entrypoint" in data and len(data["entrypoint"]) > 0
```

**Frontend Property Tests** (fast-check for JavaScript):

```javascript
import fc from 'fast-check';

test('Property 1: Prevents submission with empty/whitespace prompts', () => {
  fc.assert(
    fc.property(
      fc.string().filter(s => s.trim() === ''),
      (emptyPrompt) => {
        render(<App />);
        fireEvent.change(screen.getByRole('textbox'), { target: { value: emptyPrompt } });
        fireEvent.click(screen.getByRole('button', { name: /generate/i }));
        expect(mockApiCall).not.toHaveBeenCalled();
      }
    ),
    { numRuns: 100 }
  );
});
```

### Integration Testing

**End-to-End Test Example** (Playwright):

```javascript
test('complete generation flow', async ({ page }) => {
  await page.goto('http://localhost:3000');
  await page.fill('textarea[name="prompt"]', 'Create a web challenge on port 8080 using nginx');
  await page.click('button:has-text("Generate")');
  await page.waitForSelector('text=Success');
  
  // Verify download buttons
  expect(await page.locator('button:has-text("docker-compose.yml")').count()).toBe(1);
  expect(await page.locator('button:has-text("Dockerfile")').count()).toBe(1);
  expect(await page.locator('button:has-text("entrypoint.sh")').count()).toBe(1);
});
```

### Test Coverage Goals

- Agent: 90% code coverage
- React: 80% code coverage
- All 16 correctness properties implemented as property tests

## Implementation Notes

### Python3 Requirement
- All Python code in the agent service MUST use Python 3.x
- Dockerfile specifies Python 3.11+ base image
- All scripts and modules must be compatible with Python 3.x syntax

### Container-Only Testing
- **All tests MUST run inside containers only**
- Do NOT run tests on the host machine
- Use `docker-compose exec agent pytest` to run agent tests inside the container
- Use `docker-compose exec react npm test` to run React tests inside the container
- No host environment testing - all dependencies are containerized
- This ensures reproducibility and eliminates host environment variables/conflicts
