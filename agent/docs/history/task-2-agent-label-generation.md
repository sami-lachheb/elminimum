# Task 2: Agent LABEL Generation - Completion Report

**Date**: 2024-01-15  
**Spec**: agent-lab-deployment-integration  
**Status**: ✅ Complete

## Summary

Task 2 required updating the agent to generate Dockerfiles with metadata LABELs for lab-service extraction. Upon investigation, all subtasks were already implemented in previous work:

- **Task 2.1**: prompts.yaml already includes LABEL instructions
- **Task 2.2**: dockerfile_validator.py already validates LABELs and EXPOSE
- **Task 2.3**: Agent already writes to `/challenges/generated/{generation_id}/`
- **Task 2.4**: Comprehensive testing verified all requirements

## Implementation Details

### Task 2.1: Update prompts.yaml (Already Complete)

**Location**: `services/agent/app/core/prompts.yaml`

The Dockerfile template already includes all required LABEL instructions:

```yaml
dockerfile:
  template: |
    Generate a Dockerfile for a CTF challenge with the following specifications:
    
    Challenge Name: {challenge_name}
    Description: {description}
    Ports: {ports}
    Base Image: {base_image}
    Difficulty: {difficulty}
    Protocol: {protocol}
    Category: {category}
    
    Create a valid Dockerfile that:
    1. Uses the specified base image as FROM instruction
    2. Includes LABEL instructions for metadata (REQUIRED):
       - LABEL challenge.title="{challenge_name}"
       - LABEL challenge.difficulty="{difficulty}"
       - LABEL challenge.protocol="{protocol}"
       - LABEL challenge.category="{category}"
    3. Includes COPY instructions for challenge files
    4. Includes EXPOSE instructions for all specified ports
    5. Includes CMD or ENTRYPOINT instructions
```

**Required LABELs**:
- `challenge.title`: Challenge display name
- `challenge.difficulty`: easy | medium | hard
- `challenge.protocol`: http | https | tcp | udp
- `challenge.category`: web | crypto | pwn | reverse | forensics | misc

### Task 2.2: Dockerfile Validation (Already Complete)

**Location**: `services/agent/app/utils/dockerfile_validator.py`

The validator implements comprehensive validation:

1. **Label Validation** (`validate_dockerfile_labels`):
   - Checks all 4 required LABELs are present
   - Validates difficulty is one of: easy, medium, hard
   - Validates protocol is one of: http, https, tcp, udp
   - Validates category is one of: web, crypto, pwn, reverse, forensics, misc

2. **EXPOSE Validation** (`validate_dockerfile_expose`):
   - Ensures at least one EXPOSE instruction exists
   - Extracts port numbers (1-65535 range)
   - Handles multiple ports per EXPOSE line

3. **Entrypoint Validation** (`validate_dockerfile`):
   - Verifies CMD or ENTRYPOINT instruction exists

**Integration**: The generator calls `validate_dockerfile()` after generating the Dockerfile content, ensuring validation happens before files are written to disk.

### Task 2.3: Output Directory (Already Complete)

**Location**: `services/agent/app/core/config.py`

```python
OUTPUT_DIRECTORY = Path(os.getenv("OUTPUT_DIRECTORY", "/challenges/generated"))
```

**Location**: `services/agent/app/services/generator.py`

The generator returns:
```python
return {
    "docker_compose": docker_compose_content.strip(),
    "dockerfile": dockerfile_content.strip(),
    "entrypoint": entrypoint_content.strip(),
    "generation_id": generation_id,
    "output_path": str(output_path),
    "challenge_path": f"generated/{generation_id}",  # ← For lab-service
}
```

**API Response Schema** (`services/agent/app/models/schemas.py`):
```python
class GenerationResponse(BaseModel):
    docker_compose: str
    dockerfile: str
    entrypoint: str
    generation_id: str
    output_path: str
    challenge_path: str  # ← Relative path for lab-service
```

### Task 2.4: Testing (Completed)

**Test File**: `services/agent/tests/test_task_2_4_agent_label_generation.py`

**Test Coverage**:
1. ✅ Files written to `/challenges/generated/{generation_id}/`
2. ✅ Dockerfile contains all 4 required LABELs
3. ✅ EXPOSE instruction present
4. ✅ API response includes `challenge_path`
5. ✅ Difficulty value validation (easy/medium/hard)
6. ✅ Protocol value validation (http/https/tcp/udp)
7. ✅ Category value validation (web/crypto/pwn/reverse/forensics/misc)
8. ✅ CMD or ENTRYPOINT instruction present

**Test Results**:
```
✓ Task 2.4 verification passed for generation_id: cc6fda16
✓ Files written to: challenges/generated/cc6fda16
✓ challenge_path: generated/cc6fda16
✓ All required LABELs present
✓ EXPOSE instruction present
✓ Difficulty: easy
✓ Protocol: http
✓ Category: web
```

## Validation Tests

### Test 1: Valid Dockerfile with All LABELs
```bash
docker-compose exec -T generator-agent python3 -c "
from app.utils.dockerfile_validator import validate_dockerfile

dockerfile_content = '''FROM python:3.11
LABEL challenge.title=\"SQL Injection Web Challenge\"
LABEL challenge.difficulty=\"easy\"
LABEL challenge.protocol=\"http\"
LABEL challenge.category=\"web\"
WORKDIR /app
EXPOSE 5000
CMD [\"/entrypoint.sh\"]
'''

result = validate_dockerfile(dockerfile_content)
print('Validation passed!')
"
```
**Result**: ✅ Passed

### Test 2: Missing LABELs
```bash
docker-compose exec -T generator-agent python3 -c "
from app.utils.dockerfile_validator import validate_dockerfile, DockerfileValidationError

dockerfile_content = '''FROM python:3.11
WORKDIR /app
EXPOSE 5000
CMD [\"/entrypoint.sh\"]
'''

try:
    validate_dockerfile(dockerfile_content)
except DockerfileValidationError as e:
    print(f'Correctly failed: {str(e)}')
"
```
**Result**: ✅ Correctly failed with "Dockerfile missing required LABELs"

### Test 3: Missing EXPOSE
```bash
docker-compose exec -T generator-agent python3 -c "
from app.utils.dockerfile_validator import validate_dockerfile, DockerfileValidationError

dockerfile_content = '''FROM python:3.11
LABEL challenge.title=\"Test\"
LABEL challenge.difficulty=\"easy\"
LABEL challenge.protocol=\"http\"
LABEL challenge.category=\"web\"
WORKDIR /app
CMD [\"/entrypoint.sh\"]
'''

try:
    validate_dockerfile(dockerfile_content)
except DockerfileValidationError as e:
    print(f'Correctly failed: {str(e)}')
"
```
**Result**: ✅ Correctly failed with "Dockerfile must contain at least one EXPOSE instruction"

### Test 4: Invalid Difficulty Value
```bash
docker-compose exec -T generator-agent python3 -c "
from app.utils.dockerfile_validator import validate_dockerfile, DockerfileValidationError

dockerfile_content = '''FROM python:3.11
LABEL challenge.title=\"Test\"
LABEL challenge.difficulty=\"impossible\"
LABEL challenge.protocol=\"http\"
LABEL challenge.category=\"web\"
WORKDIR /app
EXPOSE 5000
CMD [\"/entrypoint.sh\"]
'''

try:
    validate_dockerfile(dockerfile_content)
except DockerfileValidationError as e:
    print(f'Correctly failed: {str(e)}')
"
```
**Result**: ✅ Correctly failed with "Invalid difficulty 'impossible'"

## Example Generated Dockerfile

```dockerfile
FROM python:3.11

LABEL challenge.title="SQL Injection Web Challenge"
LABEL challenge.difficulty="easy"
LABEL challenge.protocol="http"
LABEL challenge.category="web"

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir flask

EXPOSE 5000

CMD ["/entrypoint.sh"]
```

## Files Modified

None - all functionality was already implemented.

## Files Created

- `services/agent/tests/test_task_2_4_agent_label_generation.py` - Comprehensive test for Task 2.4
- `services/agent/docs/history/task-2-agent-label-generation.md` - This completion report

## Requirements Validated

- ✅ **Requirement 6.1**: Agent writes to `/challenges/generated/{generation_id}/`
- ✅ **Requirement 7.2**: Dockerfile contains `LABEL challenge.title`
- ✅ **Requirement 7.3**: Dockerfile contains `LABEL challenge.difficulty`
- ✅ **Requirement 7.4**: Dockerfile contains `LABEL challenge.protocol`
- ✅ **Requirement 7.5**: Dockerfile contains `EXPOSE` instructions

## Next Steps

Task 2 is complete. The agent now:
1. Generates Dockerfiles with all required metadata LABELs
2. Validates LABELs and EXPOSE instructions before saving
3. Writes files to the correct shared volume path
4. Returns `challenge_path` in API responses for lab-service integration

Ready to proceed to **Task 3: Lab-Service Build Endpoint**.
