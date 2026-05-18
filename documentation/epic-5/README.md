# Epic 5: AI Scenario Generation

Epic 5 provides the "GCSLP AI Training Dashboard"—a conversational platform that allows authors to generate, build, and deploy CTF challenges using natural language.

## System Overview

The AI Scenario Generation system is a complex integration of three major services:

1.  **Generator Agent (Backend)**: A FastAPI service using **LangGraph** to manage the stateful conversation, LLM orchestration (OpenRouter), and CTFd registration.
2.  **Training Frontend (React)**: A high-fidelity dashboard for interacting with the agent, monitoring builds, and managing challenge history.
3.  **Lab Service (Orchestrator)**: Provides the REST APIs for building Docker images from the generated files, managing container lifecycles, and returning real-time status/access information to the training dashboard.

## Architecture Map

```mermaid
graph TD
    User[Author] -->|Prompt| FE[AI Frontend]
    FE -->|API| Agent[Generator Agent]
    Agent -->|LangGraph| LLM[OpenRouter/Qwen-3]
    Agent -->|File IO| Vol[(Shared Challenges Volume)]
    Agent -->|REST| CTFd[CTFd Platform]
    
    FE -->|Build/Deploy| Lab[Lab Service]
    Lab -->|Docker Build| Vol
```

## Core Features

- **Conversational Design**: Uses LangGraph to maintain context and provide post-generation assistance.
- **Automated Registration**: The agent automatically creates the CTFd challenge, metadata, and flags.
- **Direct Build-to-Lab**: Integrated UI for building Docker images directly from generated code without leaving the dashboard.
- **Filesystem Source-of-Truth**: All generations are stored in `challenges/generated/{gen_id}/` for easy Git tracking and verification.

## Documentation Index
- [**Agent State Machine**](agent-state-machine.md): Deep dive into LangGraph nodes and persistence.
- [**Generation & Build Pipeline**](generation-and-build-pipeline.md): The path from natural language to Docker images.
- [**Automated Registration Flow**](automated-registration-flow.md): How the agent interacts with CTFd as a Super Admin.
- [**Implementation Gaps**](implementation-gaps.md): Audit of Phase 2/3 progress and known limitations.
