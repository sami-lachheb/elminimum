# Implementation Gaps: Epic 5

While Phase 1 is highly functional, the current audit reveals several missing features from the original design and some production-readiness gaps.

## 1. Missing Conversational Phases
- **Phase 2: Requirements Gathering**: The agent does not yet implement a dedicated "gathering" loop. It currently transitions from **`requirements parsing`** to generation without asking clarifying questions (e.g., "What language do you want for the exploit script?").
- **Phase 3: Approval Gates**: The agent automatically registers the challenge in CTFd. The original design called for an **Approval Node** (using LangGraph `interrupt()`) where the user must explicitly approve the generated files before the **`ctfd registration`** node is executed.

## 2. Error Hardening
- **Partial Failure Handling**: If the `register` node fails (e.g., CTFd is down), the agent returns an error, but there is no "Retry Registration" logic. The generated files exist on disk but are "orphaned" from the database.
- **LLM Syntax Errors**: While the design specified a `validators.py` for syntax checking, the current `generate_node` does not always halt registration if the generated YAML is invalid.

## 3. Capacity & Security
- **Disk Usage**: The session sweeper deletes database records, but it does **not** delete the generated files in the `challenges/generated/` directory. This will lead to long-term disk bloat.
- **Concurrent Builds**: The Lab Service build system does not have a queue. Multiple users building AI challenges simultaneously may cause host resource exhaustion.

## 4. UI/UX Limitations
- **Terminal View**: The `BuildLogs` component exists in the frontend but is not yet fully streaming in real-time; it displays logs only after completion or in large chunks.
- **Refinement Loops**: There is no "Update Challenge" node. If a user asks the agent to change a port in the post-generation chat, the agent can discuss it, but it cannot currently re-write the files or update CTFd automatically.
