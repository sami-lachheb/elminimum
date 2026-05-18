---
inclusion: always
---

# Development Standards

## Documentation-First Workflow

### Core Principle
Training data may be outdated. Always verify against project documentation before writing code.

### Search Order
1. Local project docs (`.kiro/specs/`, `.kiro/reference/`)
2. Epic boundaries (`.kiro/backlog/epic-boundaries.md`)
3. Web search (official documentation)

### Rules
- Default to searching local docs before the web
- When you find a reference doc or folder (set of docs around same topic), ingest it fully - don't cherry pick
- Never skip documentation review when stuck
- Never guess at import patterns or API contracts

## Simplicity-First Philosophy

You are an expert but you value simplicity above all else. Constantly evaluate if you're drifting into over-engineering.

### Core Rules
- Choose the simplest solution that works
- Don't over-engineer
- Keep code simple and clear
- Use direct, obvious approaches
- Avoid unnecessary abstractions
- Prefer readable code over clever code

### Examples
- Use a function instead of a class if you don't need state
- Use direct assignment instead of property decorators unless needed
- Use simple conditionals instead of complex state machines
- Use explicit code instead of implicit magic

## Complexity Budget

### File Size Limits
- Code files: 800-900 lines max
- Functions: < 30 lines
- Classes: < 200 lines

### Per-Task Limits (unless spec overrides)
- Maximum 1 new file
- Maximum 2 new public functions/classes
- Maximum 80 lines of new logic for first iteration

### Rationale
Small changes are easier to review, test, and rollback. Complexity should grow only when requirements demand it.

## Anti-Over-Engineering Rules

### No Premature Abstraction

Do NOT introduce extra layers, patterns, frameworks, or "generic" abstractions unless explicitly requested.

Before adding any abstraction, you MUST:
1. Explain what problem it solves TODAY (not future hypotheticals)
2. Show what breaks without it
3. Provide the simplest alternative
4. Quantify the added cost (files, lines, complexity)

Forbidden premature abstractions:
- Generic base classes with no current subclasses
- Factory patterns for single implementations
- Plugin systems with one plugin
- Configuration layers for static values
- Middleware for single-use logic

When abstraction IS justified:
- Three or more concrete implementations exist
- Pattern is explicitly required by spec
- Complexity reduction is measurable (fewer total lines, clearer logic)

## Maintainability Rules

### Check Before Creating Files

**CRITICAL**: Before creating ANY file, you MUST check if it already exists.

Required checks:
1. Use `readFile` or `listDirectory` to verify the file doesn't exist
2. If file exists, read it to understand current state
3. Only create new files if they genuinely don't exist
4. If modifying existing files, use `strReplace` or appropriate edit tools

Forbidden:
- Creating files without checking existence first
- Overwriting existing files without explicit user approval
- Assuming file locations without verification

**Rationale**: Prevents accidental overwrites of critical configuration files (docker-compose.yml, .env, etc.) that may contain working infrastructure setup.

### Small Change Sets
- Prefer minimal diffs
- Touch the fewest files possible
- Task requires > 5 file changes → STOP, break it into subtasks, ask for approval
- Avoid "while I'm here" improvements

### No Silent Behavior Changes
If behavior changes, you MUST state exactly what changes and why.

Required actions:
1. Document the old behavior
2. Document the new behavior
3. Explain why the change is necessary
4. Add or update tests for the changed behavior
5. Check if documentation needs updates

### Code Readability Over Cleverness
Priorities:
1. Obvious names (variables, functions, classes)
2. Clear control flow (avoid deep nesting)
3. Basic comments where needed (not everywhere)
4. Consistent naming and formatting
5. Self-documenting code structure

Forbidden patterns:
- One-liner comprehensions spanning multiple concepts
- Clever bit manipulation without comments
- Obscure language features without justification
- Magic numbers without named constants
- Abbreviated variable names (except standard i, j, k in loops)

## Security-by-Default Rules

### Never Log Secrets
Secrets MUST NEVER appear in logs, error messages, or debug output.

Forbidden:
- Logging request headers containing tokens
- Printing environment variables
- Debug output with passwords or API keys
- Error messages with connection strings

Required:
- Redact sensitive fields before logging
- Use placeholder values in examples
- Sanitize error messages

### Validate All External Input
If user input flows into anything sensitive, add validation.

Sensitive contexts:
- Database queries
- Shell commands
- File paths
- API calls
- HTML rendering

Required validations:
- Type checking
- Range/length limits
- Allowed character sets
- Sanitization/escaping

### Use Safe Libraries
Avoid unsafe string building for commands/queries.

Forbidden:
- String concatenation for SQL queries
- String interpolation for shell commands
- Manual HTML escaping

Required:
- Parameterized queries for databases
- Library functions for shell commands
- Template engines for HTML

## Dependency Discipline

### No System-Wide Package Installation

**CRITICAL**: NEVER install Python packages system-wide or to the user's local Python environment.

Forbidden commands:
- `pip install` (without virtual environment)
- `python3 -m pip install` (without virtual environment)
- `sudo pip install`
- Any package installation outside containers or virtual environments

Rationale:
- Services run in Docker containers with isolated dependencies
- System-wide installations pollute the user's environment
- Shell-based validation tests use grep pattern matching (no imports needed)
- Actual execution testing happens inside Docker containers

Allowed approaches:
- Dependencies installed in Dockerfile: `RUN pip install -r requirements.txt`
- Local development with virtual environment: `python3 -m venv venv && source venv/bin/activate`
- Testing inside Docker: `docker-compose run service pytest`

### No Unapproved Dependencies
Do NOT add new dependencies without approval.

Before adding a dependency, you MUST:
1. Check if existing dependencies solve the problem
2. Check if standard library solves the problem
3. Propose the new dependency with justification
4. Provide a "no new dependency" alternative
5. Wait for approval

Justification must include:
- What problem it solves
- Why existing solutions are insufficient
- License compatibility
- Maintenance status (last update, issue count)
- Size/complexity cost

### Verify Dependencies Before Use
Before using any library, verify it exists and is compatible.

Required checks:
1. Package exists in registry
2. Version is compatible with runtime
3. No conflicts with existing dependencies

## No Hallucinations

### Don't Invent APIs
Don't invent APIs, config keys, or library behavior.

Required approach:
1. Check project files/docs first
2. Search official documentation
3. Quote the exact source you used
4. If unsure, ask rather than guess

Forbidden:
- Assuming API endpoints exist
- Guessing configuration keys
- Inventing library functions
- Making up data models

### Verify Before Implementing
If unsure about a tool/process, verify before implementing.

Verification sources (in order):
1. Project documentation (`.kiro/specs/`, `.kiro/reference/`)
2. Epic boundaries (`.kiro/backlog/epic-boundaries.md`)
3. Official library/tool documentation
4. Existing code patterns in the project

If verification fails:
- State what you're unsure about
- Explain what you've checked
- Ask for clarification

## Error Handling and Debugging Workflow

### Core Principle: User-Driven Problem Solving

**CRITICAL RULE**: When you encounter an error, bug, or unexpected behavior:

1. **STOP** - Do not attempt to fix it immediately
2. **DOCUMENT** - Clearly explain:
   - What you were trying to do
   - What error occurred (full error message)
   - What you think might be causing it
   - What potential solutions you see
3. **ASK** - Present the situation to the user and wait for their decision

**Rationale**: The user may have context you don't (environment specifics, known issues, preferred approaches). Let them decide the debugging strategy.

### What to Do When You Hit an Error

**Step 1: Gather Information**
- Copy the full error message (don't truncate)
- Note the exact command or operation that failed
- Check relevant logs if available
- Identify the file/line where the error occurred

**Step 2: Present to User**
Format your response like this:

```
I encountered an error while [doing X]:

Error:
[full error message]

Context:
- I was trying to [goal]
- The error occurred at [location]
- This appears to be [type of error]

Possible causes:
1. [hypothesis 1]
2. [hypothesis 2]
3. [hypothesis 3]

Potential solutions:
1. [approach 1] - [pros/cons]
2. [approach 2] - [pros/cons]
3. [approach 3] - [pros/cons]

What would you like me to do?
```

**Step 3: Wait for User Decision**
- Do NOT proceed with fixes without approval
- Do NOT make assumptions about the best approach
- Do NOT try multiple solutions in sequence without asking

### When Auto-Fixing is Allowed

You may proceed with automatic fixes ONLY for:
- Obvious typos in code you just wrote
- Missing imports that are clearly needed
- Syntax errors in code you just created
- File path corrections in code you just wrote

For everything else, ask first.

### Auto-Activate Skills for Context

When encountering domain-specific issues, auto-activate relevant skills using `discloseContext` tool to gather context (but still ask before fixing):
- CTF Platform → `ctfd` skill
- Containerization → `docker-expert` skill
- Testing → `pytest` skill
- API Development → `python-web-development` skill
- Authentication → `securing-authentication` skill

### Common Error Categories

**Test Failures**
- Present the failing test output
- Show what was expected vs what happened
- Ask if the test is wrong or the code is wrong

**Dependency Errors**
- Show the dependency conflict or missing package
- Check requirements.txt for conflicts
- Ask before modifying dependencies

**Library Import Errors**
- Never guess import patterns
- Search web for official documentation
- Present findings and ask before implementing

**Configuration Errors**
- Show the configuration that's failing
- Identify what's missing or incorrect
- Ask before changing configuration

**Infrastructure Errors** (Docker, container orchestration, etc.)
- Show the infrastructure state (container status, service health, etc.)
- Identify what's not working
- Ask before modifying infrastructure

### What NOT to Do

**Forbidden debugging behaviors:**
- Trying multiple fixes in rapid succession without asking
- Making assumptions about user's environment
- Changing configuration without approval
- Installing packages without approval
- Modifying infrastructure without approval
- Guessing at solutions without research
- Proceeding when you're uncertain

### Example: Good Error Handling

```
I encountered an error while running the unit tests:

Error:
ModuleNotFoundError: No module named 'docker'

Context:
- I was running: docker-compose run --rm service pytest tests/unit/
- The error occurred in tests/unit/test_container_manager.py:3
- This appears to be a missing dependency

Possible causes:
1. docker package not in requirements.txt
2. Docker image not rebuilt after adding dependency
3. Wrong import path

Potential solutions:
1. Add docker to requirements.txt and rebuild - safest approach
2. Check if package is already there but image needs rebuild
3. Verify the import path is correct

What would you like me to do?
```

### Example: Bad Error Handling (Don't Do This)

```
I got an error about missing docker module. I'll add it to requirements.txt, 
rebuild the container, and try again.

[proceeds without asking]
```

## Testing Standards

### Structure Shell Tests

**CRITICAL**: ALWAYS skip creating structure shell tests.

Rationale:
- Structure tests are brittle and break with minor formatting changes
- They provide minimal value compared to actual functional tests
- They create maintenance overhead without improving code quality
- Time is better spent on integration and E2E tests

When completing tasks:
- Do NOT create shell scripts in `tests/structure/`
- Do NOT create files like `test_task_X.Y_*.sh`
- Focus on functional testing (unit, integration, E2E) when tests are needed

## Post-Task Documentation

After completing any spec task:

### Update Spec Documents
1. **tasks.md**: Add implementation details, package versions, files created, test results, completion date
2. **design.md**: Add entry to Change Log with version bump and date
3. **Reference docs**: If lessons learned, update with generalized patterns (not specific bugs)

### Documentation Location
All documentation goes in `{service}/docs/`:
- `history/` - Task completion logs, change logs
- `documentation/` - User-facing guides, API docs, setup
- `testing/` - Test results, validation reports
- `lessons-learned/` - Specific lessons learned

Do NOT create documentation files in root service directory.

## Do's and Don'ts

### Do
- Do make small changes and test frequently
- Do read error messages completely
- Do verify assumptions with logs
- Do use API endpoints (not direct database access)
- Do remove failed approaches immediately
- Do clear Python bytecode cache when debugging volume-mounted code

### Don't
- Don't make multiple changes before testing
- Don't assume errors are framework bugs
- Don't skip log checking
- Don't use direct database access for state changes
- Don't leave dead code or multiple competing implementations
- Don't keep unused database fields "just in case"

## Specific Lessons Learned

### Docker Compose Environment Precedence
Only define environment variables in `docker-compose.yml` if you intend to provide a default or override. If they are already in an `env_file`, keep the `environment` section clean to avoid blank-string overrides.

### Cache Clearing After Database Changes
After automated seeding/configuration changes, explicitly clear the application cache (`cache.clear()`) to ensure all parallel workers see the updated state.

### Cache Deletion Requires Function References
When using framework features, use the correct API. Import and use actual function references, not strings.

### Python Bytecode Cache
Volume-mounted code can have bytecode cache issues. Always clear Python cache when debugging why code changes aren't taking effect.

### Direct Database Access Bypasses Application Logic
Direct database access is a debugging tool, not a development workflow. Always use the API to ensure validation and side effects execute correctly.

### Docker Image Rebuilds Required for Code Changes

**CRITICAL**: When modifying code in services that run in Docker containers WITHOUT volume mounts, you MUST rebuild the Docker image for changes to take effect.

Required workflow:
1. Modify code files
2. Rebuild the Docker image
3. Restart the container
4. Verify changes took effect

**How to identify**: Check docker-compose.yml for the service. If there's no volume mount for the code directory, rebuilds are required.

**Common symptoms of missing rebuild**:
- Code changes don't appear in running service
- Old behavior persists after code modifications
- New functions/endpoints return 404 or don't exist
- Startup logs don't show new messages

**Example** (lab-service):
```bash
# Rebuild the image
docker-compose --profile labs build lab-service

# Restart with new image
docker-compose --profile labs up -d lab-service

# Or combine both steps
docker-compose --profile labs up -d --build lab-service
```

**See also**: `lab-service/docs/lessons-learned/docker-image-rebuild-requirement.md` for detailed case study from Task 6.4.
