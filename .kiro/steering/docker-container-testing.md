---
inclusion: always
---

# Docker Container Testing Path Resolution

## Critical Path Mapping

Host filesystem structure differs from container filesystem structure due to volume mounts in docker-compose.yml.

**Host structure:**
```
./agent/app/
./agent/tests/
./agent/requirements.txt
```

**Container structure (agent service):**
```
/app/app/          # Python application code
/app/tests/        # Test files
/app/requirements.txt
```

Volume mount `./agent:/app` maps host `./agent/` directory to container `/app/` directory.

## Test Execution Rules

**WRONG - Host paths fail inside container:**
```bash
docker-compose exec agent pytest agent/tests/test_main.py
# Error: file or directory not found: agent/tests/test_main.py
```

**WRONG - Absolute paths with /app prefix fail:**
```bash
docker-compose exec agent pytest /app/agent/tests/test_main.py
# Error: file or directory not found: /app/agent/tests/test_main.py
```

**CORRECT - Container-relative paths:**
```bash
docker-compose exec agent pytest tests/test_main.py
# Works: container working directory is /app, tests/ is relative to that
```

**CORRECT - Absolute container paths:**
```bash
docker-compose exec agent pytest /app/tests/test_main.py
# Works: /app/tests/ exists in container filesystem
```

## Path Resolution Algorithm

1. Identify container working directory (usually `/app` from Dockerfile WORKDIR)
2. Map host path to container path using volume mount definition
3. Remove host prefix, use container-relative or absolute container path

**Example:**
- Host path: `./agent/tests/test_main.py`
- Volume mount: `./agent:/app`
- Container working dir: `/app`
- Container-relative path: `tests/test_main.py`
- Container absolute path: `/app/tests/test_main.py`

## Verification Commands

**Check container working directory:**
```bash
docker-compose exec agent pwd
# Output: /app
```

**List container filesystem:**
```bash
docker-compose exec agent ls -la
# Shows: app/, tests/, requirements.txt (not agent/)
```

**Verify test file location:**
```bash
docker-compose exec agent ls -la tests/
# Shows: test_main.py, test_parser.py, etc.
```

## Common Mistakes

1. Using host paths inside container commands
2. Doubling path prefixes (/app/agent/ instead of /app/)
3. Running tests on host instead of inside container
4. Assuming container filesystem mirrors host filesystem

## Design Document Reference

From design.md "Container-Only Testing" section:
- All tests MUST run inside containers only
- Use `docker-compose exec agent pytest` for agent tests
- Use `docker-compose exec react npm test` for React tests
- No host environment testing

Container working directory is `/app` because volume mount maps `./agent` → `/app`, not `./agent` → `/app/agent`.
