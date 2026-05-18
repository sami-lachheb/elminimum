---
inclusion: always
---

# Core Principles

## Infrastructure Philosophy

- Declarative over imperative: Infrastructure as code
- GitOps-driven: All changes tracked and versioned
- Container-first: Isolation and portability by default
- Reproducible: Environments rebuildable from source

## API Philosophy

- Standards-based: REST only (no GraphQL, no protobuf)
- Versioned: Breaking changes require new API versions
- Documented: OpenAPI/Swagger required for all public APIs
- Secure by default: Authentication and authorization required

## Security Standards

### Mandatory Security Invariants

1. **Encryption Everywhere**
   - All external communications MUST use TLS 1.3 (no fallback)
   - All internal service communications MUST be encrypted
   - All data at rest MUST be encrypted where sensitive
   - Sensitive data: credentials, tokens, PII, report contents, user activity logs

2. **Authentication & Authorization**
   - All API endpoints MUST require authentication
   - Kong validates JWT (RS256) before routing
   - All operations MUST enforce authorization checks
   - Multi-factor authentication MUST be available for privileged accounts

3. **Secrets Management**
   - Secrets MUST NEVER be stored in code or version control
   - Secrets injected at runtime via `env_file` (Docker Compose)
   - Secrets MUST be centrally managed and rotatable
   - Secret access MUST be auditable

4. **Isolation by Default**
   - Challenge environments MUST be isolated at compute, network, and resource levels
   - Platform-level privilege escalation and container escape MUST be prevented
   - Resource consumption MUST be bounded
   - Network access MUST be restricted to necessary paths only

5. **Audit & Observability**
   - Security-relevant events MUST be logged (structured JSON)
   - Authentication attempts MUST be auditable
   - Privileged operations MUST be traceable

6. **Least Privilege**
   - Services MUST run with minimum required permissions
   - Users MUST have minimum required access
   - Default deny MUST be the baseline policy

7. **Defense in Depth**
   - Multiple security layers MUST exist
   - Single point of failure MUST be avoided
   - Failure MUST default to secure state

## API Standards

All services exposing external APIs MUST:
- Support REST (no GraphQL, no protobuf)
- Provide OpenAPI/Swagger documentation
- Version APIs in URL path (e.g., `/api/v1/`)
- Require authentication on all endpoints (validated by Kong API Gateway)
- Return HTTP status codes (REST standard)
- Return JSON error responses (no stack traces in production)

## Testing Standards

**Reference**: See [`.kiro/reference/testing-strategy.md`](../reference/testing-strategy.md) for comprehensive testing patterns, examples, and best practices.

### Testing Hierarchy

Tests are organized in two tiers, each serving a distinct purpose:

#### 1. Unit/Integration Tests (pytest Inside Containers)

**Purpose**: Verify code logic, business rules, and component integration

**Rules**:
- Run pytest ONLY inside Docker containers with all dependencies installed
- Use fixtures for database setup, mocking, and test data
- Test business logic, validation, error handling, edge cases
- Mock external dependencies (external APIs, third-party services)
- **ALWAYS verify required containers are running before executing tests**

**Pre-Test Verification**:
```bash
# Verify required containers are running
docker-compose ps | grep -E "(service-name|database-name)"

# If containers not running, start them
docker-compose up -d service-name
```

**Execution**:
```bash
# Run tests inside container
docker-compose run --rm service-name pytest tests/unit/
docker-compose run --rm service-name pytest tests/integration/

# With coverage
docker-compose run --rm service-name pytest --cov=app tests/
```

**Test Organization**:
```
tests/
├── unit/              # Isolated logic tests (mocked dependencies)
│   ├── test_validators.py
│   ├── test_template_manager.py
│   └── test_resource_manager.py
├── integration/       # Component integration (real database, mocked external APIs)
│   ├── test_deployment_flow.py
│   └── test_api_endpoints.py
└── conftest.py       # Shared fixtures
```

**Rationale**: Comprehensive functional validation in isolated environment

#### 2. End-to-End Tests (Full Stack with Real Dependencies)

**Purpose**: Validate complete workflows with real infrastructure

**Rules**:
- Tests actual resource creation, API calls, and cleanup
- Run against test environment only (never production)
- **ALWAYS verify required services are running before executing tests**

**Pre-Test Verification**:
```bash
# Verify services are running
docker-compose ps

# Verify all required services are healthy
docker-compose ps | grep -E "(Up|healthy)"
```

**Execution**:
```bash
# Run E2E tests
./tests/e2e/test_full_deployment.sh

# Or via Docker
docker-compose run --rm service-name pytest tests/e2e/
```

**What to Test**:
- Complete deployment flow (API → Database → Container → Running Service)
- Resource creation verification (docker ps, API health checks)
- Cleanup operations (resource deletion, container removal)
- Error scenarios (service unavailable, resource conflicts)

**Rationale**: Validate real-world behavior with actual infrastructure

### Test Execution Guidelines

**Pre-Test Verification (MANDATORY)**:
Before running any tests, verify required infrastructure is running:

```bash
# For Unit/Integration Tests
docker-compose ps | grep -E "(service-name|database-name)"

# For E2E Tests
docker-compose ps                    # Verify all services running
```

**During Development** (Task Implementation):
- Verify containers running before tests
- Run unit tests inside container for logic verification
- Document E2E test requirements

**Before Merging** (PR Validation):
- All unit/integration tests must pass inside containers
- E2E tests run if infrastructure available (optional for MVP)

**In CI/CD**:
- Unit/integration tests with test database
- E2E tests with test environment

### General Testing Rules

- Unit tests for complex business logic and validation
- Integration tests for API endpoints and database operations
- E2E tests for critical workflows (deploy, cleanup)
- Property tests: max 2-3 core invariants per service
- No tests for simple CRUD operations without business logic

## Technology Constraints (Prohibited)

### Security Constraints
- No plaintext secrets: Ever, anywhere
- No unencrypted external traffic: TLS 1.3 minimum (HTTP allowed for local development only)
- No privileged containers: Forbidden (ask before proceeding if you think you need this)
- No shared credentials: Service accounts only

### Architecture Constraints
- No tight coupling: Services communicate via Kong API Gateway only
- No shared databases: Each service owns its data
- No long-running synchronous chains: Operations > few seconds must be async
- No single points of failure: Redundancy required for critical paths

### Development Constraints
- No vendor lock-in: No proprietary runtime dependencies for core execution paths
- No undocumented APIs: All interfaces must be documented
- No untested code: Critical paths require test coverage
- No unversioned deployments: All releases must be tagged

## Development Conventions

### Python Version
ALWAYS use `python3` explicitly in all commands, scripts, and documentation.

### Code Quality
- File size limit: 800-900 lines max (applies to ALL files including test files)
- Service directories must be neatly designed before implementation
- Value simplicity: constantly evaluate if drifting into over-engineering
- No classes for simple logic (use functions)
- No callback-based async (use async/await)

### Inter-Service Communication
- CTFd ← Kong ← External clients
- Environment Orchestrator ← Kong ← External clients
- Environment Orchestrator → CTFd (webhooks via CTFD_WEBHOOK_URL)
- All communication via REST APIs through Kong

### Logging
- Structured JSON logs
- Correlation IDs (not yet implemented)
- Kong file-log plugin to stdout

### Documentation
Service docs in `{service}/docs/`:
- `history/` - Implementation history
- `documentation/` - User-facing docs
- `testing/` - Test results
- `lessons-learned/` - Specific lessons learned
