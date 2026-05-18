# Screenshot Guide: Epic 5 (AI Scenario Generation)

These screenshots showcase the core value of the GCSLP platform: an agentic AI workflow that transforms natural language into production-ready CTF challenges.

## 1. AI Training Dashboard (Empty State)
- **What to capture**: The main dashboard showing the conversational sidebar and the central prompt area.
- **Stakeholder Value**: Displays the high-fidelity, professional UI design of the generator platform.

![AI Training Dashboard (Empty State)](AI%20Training%20Dashboard%20(Empty%20State).png)

## 2. Challenge Generation Phase
- **What to capture**: The "Generating Challenge..." status indicators and progress bars.
- **Visual Goal**: Show that the system is performing multi-stage LLM reasoning (**requirements parsing** -> **dockerfile generation** -> **ctfd registration**).

![Challenge Generation Phase](Challenge%20Generation%20Phase.png)

## 3. End-to-End Generation & Access
- **What to capture**: The agent's final response in the chat, along with the "Built" status and the "Access Information" (URL) in the side panel.
- **Visual Goal**: Proves the complete lifecycle: Requirements Gathering -> **ctfd registration** -> Docker Build -> Active Deployment.
- **Technical Jury Value**: Confirms that the AI Agent and the Lab Orchestrator are working in unison to provide an immediate "Access URL" to the user.

![Agent response + deployed & built & access info](Agent%20response%20+%20deployed%20&built%20&%20access%20info.png)

## 4. LangGraph State Machine (LangSmith Overview)
- **Tool**: LangSmith Tracing
- **What to capture**: The waterfall trace showing the execution of the core workflow nodes.
- **Technical Jury Value**: Demonstrates enterprise-grade observability. It proves the system isn't just a "black box" but a structured state machine with clear entry and exit points for each generation phase.

![LangGraph State Machine](langsmith%20simplified%20flow.png)

## 5. Deep-Dive: Multi-Stage File Generation (LangSmith)
- **Tool**: LangSmith Tracing (Nested Views)
- **What to capture**: The individual traces for the **docker compose generation**, **dockerfile generation**, and **entrypoint generation** nodes.
- **Visual Goal**: Showcase the specific prompts used to enforce security constraints (e.g., non-root users, lightweight images) and how the model responded to each.
- **Technical Jury Value**: Proves the "Two-Stage" generation pipeline (Parsing -> Generation) where each infrastructure artifact is treated as a separate, verifiable unit of work.

![Deep-Dive File Generation](langsmith%20generation%20steps.png)

---
**Tip**: The LangSmith trace is critical for technical juries to understand the "Agentic" nature of the platform beyond simple prompt engineering.
