# LangChain & LangGraph Learning Curriculum

## Overview

This specification defines a comprehensive learning curriculum for LangChain and LangGraph, using the existing CTF challenge generator agent service as the primary teaching tool. The curriculum bridges theory and practice by mapping real codebase patterns to framework concepts, providing hands-on exercises, and culminating in a capstone project.

## Purpose

Transform the CTF challenge generator project into a practical learning resource that:
- Teaches LangChain fundamentals through real-world code examples
- Introduces LangGraph concepts with practical applications
- Provides hands-on exercises based on existing implementation
- Prepares learners for production LLM application development

## Target Audience

Developers with:
- Basic Python knowledge (functions, classes, async/await)
- Familiarity with REST APIs and web development
- Interest in building LLM-powered applications
- 12-15 hours per week for 8-10 weeks

## Curriculum Structure

### Module 1: LangChain Fundamentals (Weeks 1-2)
**Focus:** Core concepts using existing codebase patterns

**Topics:**
- LLM initialization and configuration
- Prompt templates and variable injection
- LCEL chain composition (prompt | llm)
- Output parsers with Pydantic validation
- Synchronous and async invocation

**Codebase References:**
- `agent/app/services/parser.py` - Simple chain example
- `agent/app/services/generator.py` - Complex chain patterns
- `agent/app/core/prompts.yaml` - Prompt engineering
- `agent/app/models/schemas.py` - Structured outputs

**Exercises:** 3 practical exercises modifying existing code

### Module 2: Advanced LangChain Patterns (Weeks 3-4)
**Focus:** Production-ready patterns and optimizations

**Topics:**
- Async/await patterns with LangChain
- Retry logic with tenacity
- LangSmith tracing and observability
- Streaming responses
- Token usage optimization

**Codebase References:**
- `agent/app/services/generator.py` - Retry decorators, async patterns
- `agent/app/api/v1/routes/generation.py` - API integration
- Response metadata extraction patterns

**Exercises:** 4 practical exercises extending functionality

### Module 3: LangGraph Introduction (Weeks 5-6)
**Focus:** State-based workflows (new concepts, not in current codebase)

**Topics:**
- State graphs and node definitions
- Conditional routing and edges
- Multi-agent workflows
- Human-in-the-loop patterns
- Persistence and checkpointing

**Learning Approach:**
- Theoretical foundation with code examples
- Convert existing linear flow to LangGraph
- Build validation loops and retry logic
- Implement multi-agent architecture

**Exercises:** 4 practical exercises building graph-based workflows

### Module 4: Production Patterns (Weeks 7-8)
**Focus:** Deployment, monitoring, and optimization

**Topics:**
- Production error handling
- Comprehensive observability
- Response caching with Redis
- Rate limiting and quota management
- Multi-model support and fallbacks
- Security best practices

**Codebase References:**
- Error handling patterns from `generation.py`
- Configuration management from `config.py`
- Testing strategies from `tests/`

**Exercises:** 5 practical exercises implementing production features

### Capstone Project (Weeks 9-10)
**Goal:** Enhanced CTF Generator with LangGraph

**Requirements:**
- Convert existing flow to LangGraph workflow
- Add validation loop with automatic retries
- Implement human-in-the-loop approval
- Build multi-agent architecture
- Add streaming, caching, and multi-model support
- Comprehensive testing and documentation

**Deliverables:**
- Working LangGraph implementation
- Full test suite (unit, integration, property-based)
- Architecture documentation
- Deployment guide

## Key Features

### 1. Codebase-Driven Learning
- Every concept mapped to real implementation
- Learn by reading and modifying actual production code
- Understand design decisions and tradeoffs

### 2. Progressive Complexity
- Start with simple chains, progress to complex graphs
- Build on previous knowledge systematically
- Clear prerequisites for each module

### 3. Practical Exercises
- 16+ hands-on exercises across all modules
- Starter code with failing tests
- Solution code with explanations
- Automated validation

### 4. Production Focus
- Real-world patterns from actual service
- Error handling, retry logic, observability
- Performance optimization and cost control
- Security best practices

### 5. Comprehensive Resources
- Curated external documentation links
- Interactive Jupyter notebooks
- Video walkthroughs (planned)
- Troubleshooting guides

## Learning Outcomes

By completing this curriculum, learners will be able to:

1. **Build LangChain Applications**
   - Initialize and configure LLMs with custom endpoints
   - Create prompt templates with variable injection
   - Compose chains using LCEL syntax
   - Parse structured outputs with Pydantic

2. **Implement Advanced Patterns**
   - Use async/await for concurrent operations
   - Add retry logic and error handling
   - Integrate LangSmith for observability
   - Optimize token usage and costs

3. **Design LangGraph Workflows**
   - Define state graphs with nodes and edges
   - Implement conditional routing logic
   - Build multi-agent systems
   - Add human-in-the-loop approval

4. **Deploy Production Applications**
   - Implement comprehensive error handling
   - Add caching and rate limiting
   - Monitor performance and costs
   - Write thorough tests

5. **Extend Existing Systems**
   - Understand and modify real codebases
   - Refactor linear flows to graph-based
   - Add new features incrementally
   - Maintain code quality

## Time Commitment

**Total Duration:** 8-10 weeks  
**Weekly Effort:** 12-15 hours  
**Total Hours:** 110-140 hours

**Breakdown:**
- Module 1: 20-25 hours (2 weeks)
- Module 2: 20-25 hours (2 weeks)
- Module 3: 20-25 hours (2 weeks)
- Module 4: 20-25 hours (2 weeks)
- Capstone: 30-40 hours (2-3 weeks)

## Prerequisites

### Required Knowledge
- Python 3.11+ (functions, classes, decorators, async/await)
- REST APIs and HTTP concepts
- Basic Docker usage (docker-compose up/down)
- Git and version control

### Required Tools
- Docker and Docker Compose
- Python 3.11+ (for local development)
- Git
- Code editor (VS Code recommended)

### Optional but Helpful
- FastAPI experience
- Pydantic experience
- pytest experience
- Basic understanding of LLMs

## Repository Structure

```
.kiro/specs/langchain-langgraph-learning-curriculum/
├── README.md                    # This file
├── design.md                    # Comprehensive design document
├── requirements.md              # Functional and non-functional requirements
├── tasks.md                     # Implementation task breakdown
├── .config.kiro                 # Spec configuration
└── (future)
    ├── modules/                 # Module content
    │   ├── module1/            # LangChain Fundamentals
    │   ├── module2/            # Advanced LangChain
    │   ├── module3/            # LangGraph Introduction
    │   └── module4/            # Production Patterns
    ├── exercises/              # Exercise code
    │   ├── module1/
    │   ├── module2/
    │   ├── module3/
    │   └── module4/
    ├── notebooks/              # Jupyter notebooks
    ├── capstone/               # Capstone project
    └── docs/                   # Additional documentation
```

## Codebase References

The curriculum extensively references the existing agent service:

**Core Files:**
- `agent/app/services/parser.py` - Prompt parsing with LangChain
- `agent/app/services/generator.py` - File generation with async chains
- `agent/app/core/prompts.yaml` - Prompt templates
- `agent/app/models/schemas.py` - Pydantic models
- `agent/app/core/config.py` - Configuration management
- `agent/app/api/v1/routes/generation.py` - API integration

**Test Files:**
- `agent/tests/services/test_parser.py` - Parser testing patterns
- `agent/tests/services/test_generator.py` - Generator testing patterns
- `agent/tests/api/test_generation.py` - API testing patterns

## Dependencies

### Existing (from agent service)
- langchain==1.0.0
- langchain-openai>=1.2.1,<2.0.0
- pydantic==2.12.5
- tenacity==8.2.3
- langsmith==0.1.0
- fastapi==0.129.0
- pytest==7.4.3
- hypothesis==6.98.3

### New (for curriculum)
- langgraph>=0.2.0 (Module 3)
- redis>=5.0.0 (Module 4 caching)
- jupyter>=1.0.0 (Interactive notebooks)
- pytest-asyncio>=0.21.0 (Async testing)

## External Resources

### Official Documentation
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangSmith Platform](https://smith.langchain.com/)
- [OpenRouter API](https://openrouter.ai/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

### Supplementary Resources
- Prompt engineering guides
- LLM security best practices
- Cost optimization strategies
- Production deployment guides

## Success Metrics

### Completion Metrics
- Module completion rate: >80%
- Capstone completion rate: >60%
- Exercise success rate: >90%

### Quality Metrics
- Code example validity: 100%
- File reference accuracy: 100%
- External link accessibility: >95%

### Learning Metrics
- Concept coverage: 100%
- Practical application: 100%
- Codebase mapping: 100%

### Feedback Metrics
- Learner satisfaction: >4.0/5.0
- Content clarity: >4.0/5.0
- Exercise quality: >4.0/5.0
- Time estimate accuracy: ±20%

## Implementation Phases

### Phase 1: Curriculum Document Creation (Week 1)
Create detailed module outlines, learning objectives, and exercise designs.

### Phase 2: Exercise Development (Weeks 2-3)
Develop starter code, tests, solutions, and documentation for all exercises.

### Phase 3: Resource Compilation (Week 4)
Curate external resources, create notebooks, and plan video content.

### Phase 4: Testing and Validation (Week 5)
Execute all exercises, run automated validation, and conduct pilot testing.

### Phase 5: Documentation and Deployment (Week 6)
Write comprehensive documentation, set up Docker environment, and deploy.

### Phase 6: Maintenance and Updates (Ongoing)
Regular maintenance, content updates, and community engagement.

## Contributing

This curriculum is designed to be a living document that evolves with:
- LangChain/LangGraph API changes
- Community feedback and suggestions
- New best practices and patterns
- Additional exercises and examples

Contribution guidelines will be provided after initial deployment.

## Correctness Properties

The curriculum design ensures:

1. **Learning Path Completeness:** Every LangChain/LangGraph concept is covered
2. **Progressive Complexity:** Modules increase in difficulty with proper prerequisites
3. **Practical Application:** Every concept has executable exercises
4. **Codebase Mapping Accuracy:** All patterns are accurately referenced
5. **Exercise Validity:** All exercises have clear objectives and success criteria

## License

To be determined based on project requirements.

## Contact

For questions or feedback about this curriculum specification:
- Create an issue in the repository
- Contact the project maintainers
- Join community discussions (to be set up)

---

**Specification Status:** Draft  
**Version:** 1.0.0  
**Created:** 2024-01-XX  
**Last Updated:** 2024-01-XX  
**Next Steps:** Review design and requirements, begin Phase 1 implementation
