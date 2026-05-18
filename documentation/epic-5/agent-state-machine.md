# Agent State Machine (LangGraph)

The Generator Agent uses **LangGraph** (StateGraph) to manage the challenge generation process. This allows for long-running conversations, state persistence, and complex transitions.

## 1. Graph Structure
The current implementation follows a structured sequence of generation nodes, followed by a persistent assistance loop:

```mermaid
graph TD
    START --> RP["requirements parsing"]
    RP --> DCG["docker compose generation"]
    DCG --> DFG["dockerfile generation"]
    DFG --> EG["entrypoint generation"]
    EG --> CG["compiling generation"]
    CG --> CR["ctfd registration"]
    CR --> AA["architect assistance"]
    AA --> END
```

### Nodes
- **`requirements parsing`**: Extracts structured specifications from the initial user prompt.
- **`docker compose generation`**: Generates the multi-container orchestration spec.
- **`dockerfile generation`**: Generates the primary environment container with security labels.
- **`entrypoint generation`**: Generates the initialization and flag-injection script.
- **`compiling generation`**: Finalizes the file bundle and handles atomic write-to-disk via `OutputManager`.
- **`ctfd registration`**: Registers the challenge and metadata in CTFd.
- **`architect assistance`**: Enters a conversational loop for post-generation support.

## 2. Persistence & Checkpointing
To handle long-running sessions, the agent uses an **Async SQLite Checkpointer**.

- **Storage**: `agent_checkpoints.db` (local SQLite volume).
- **Thread Management**: Each conversation is identified by a `thread_id`. The state is saved after every node transition.
- **Session Sweeper**: A background task hard-deletes sessions older than 1 hour to prevent database bloat.

## 3. Observability
All graph nodes are instrumented with **LangSmith Tracing** (`@traceable`). This provides visibility into:
- LLM latency and token usage.
- Node transition times.
- State mutation history.

## 4. State Schema
The `ChallengeAgentState` (TypedDict) tracks:
- `messages`: Full conversation history.
- `specs`: Extracted challenge parameters (image, ports, etc.).
- `challenge_id`: The ID assigned by CTFd.
- `files`: Paths to the generated artifacts.
- `phase`: Current workflow state (`generating`, `assistance`, `error`).
