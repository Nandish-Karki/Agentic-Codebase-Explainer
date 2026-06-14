# memory.md — Agentic Codebase Explainer and Demo Generator

## 1. Project Name

**Agentic Codebase Explainer and Demo Generator**

## 2. One-Line Idea

Build an Agentic AI system that reads a software project/codebase and automatically generates a clear architecture explanation, file-functionality map, demo script, improvement suggestions, and documentation report.

## 3. Why This Project Matters

Developers, students, and teams often struggle to understand an existing project quickly, especially when the codebase has many files, services, APIs, and dependencies. Before giving a demo, writing documentation, onboarding new developers, or improving the system, they need to understand:

- What the project does
- How files and modules are connected
- Which APIs, services, and components exist
- What each file is responsible for
- How data flows through the system
- Which parts are risky, incomplete, or hard to maintain
- How to explain the project in a presentation/demo

This project solves that by using multiple AI agents that inspect a codebase and generate useful engineering outputs.

## 4. Target Users

1. Students preparing project demos
2. Developers joining a new codebase
3. Teams needing quick technical documentation
4. Freelancers explaining client projects
5. Engineers preparing handover reports
6. Hackathon/workshop participants who need fast project understanding

## 5. Core Problem Statement

Given a project folder or GitHub repository, automatically analyze the codebase and produce:

- Project overview
- Architecture summary
- File-by-file explanation
- API endpoint map
- Data flow explanation
- Dependency summary
- Demo script
- Improvement suggestions
- README/report draft
- Optional architecture diagram

## 6. MVP Goal for Workshop

The MVP should be simple but impressive.

### MVP Input

A zipped codebase folder or a local project path.

### MVP Output

A generated report containing:

1. Project summary
2. Folder structure explanation
3. Important files and their purpose
4. Main execution flow
5. API/routes summary if backend exists
6. Frontend/backend connection if applicable
7. Risks or improvement suggestions
8. Demo script for presentation
9. README-style documentation

### MVP Demo Flow

1. User uploads/selects a small codebase.
2. System scans files.
3. Agents analyze the code.
4. System generates a structured report.
5. User can ask follow-up questions like:
   - “Explain this like I am a beginner”
   - “Create a 5-minute demo script”
   - “What improvements should I make?”
   - “Which files are most important?”
   - “Generate architecture diagram text”

## 7. Why This Is Agentic AI

This is not just a single prompt summarizer. It uses multiple specialized agents that collaborate.

Each agent has a role:

- One agent scans the codebase.
- One agent understands architecture.
- One agent explains files.
- One agent detects APIs and dependencies.
- One agent finds bugs and risks.
- One agent creates documentation.
- One agent creates a demo/presentation script.

The agents work in sequence or as a graph workflow.

## 8. Suggested Agent Roles

### 8.1 Repository Scanner Agent

**Responsibility:**
Scans the project folder and identifies relevant files.

**Tasks:**
- Ignore unnecessary files such as `node_modules`, `.git`, `venv`, `__pycache__`, `dist`, `build`, `.next`.
- Detect programming languages.
- Detect framework indicators.
- Build folder tree.
- Select important files for deeper analysis.

**Output:**
```json
{
  "project_type": "Python FastAPI backend / React frontend / Flask app / etc.",
  "languages": ["Python", "JavaScript"],
  "important_files": [],
  "ignored_files": [],
  "folder_tree": ""
}
```

---

### 8.2 File Understanding Agent

**Responsibility:**
Explains what each important file does.

**Tasks:**
- Summarize each file.
- Identify classes, functions, routes, services, models, utilities.
- Detect how the file connects to other files.

**Output:**
```json
{
  "file": "app/main.py",
  "purpose": "Starts FastAPI app and registers routers",
  "key_functions": [],
  "imports": [],
  "used_by": [],
  "importance": "high"
}
```

---

### 8.3 Architecture Agent

**Responsibility:**
Builds a high-level architecture explanation.

**Tasks:**
- Identify backend, frontend, database, APIs, external services.
- Explain control flow.
- Explain request-response lifecycle.
- Explain where business logic lives.

**Output:**
```text
User -> Frontend -> API Layer -> Service Layer -> Database/External APIs -> Response
```

---

### 8.4 API/Endpoint Agent

**Responsibility:**
Extracts and explains API endpoints.

**Tasks:**
- Detect FastAPI, Flask, Express, Django, or other route definitions.
- Extract HTTP method, path, request body, response shape.
- Explain endpoint purpose.

**Output:**
```json
[
  {
    "method": "POST",
    "path": "/auth/login",
    "file": "routes/auth.py",
    "purpose": "Authenticates user and returns token"
  }
]
```

---

### 8.5 Dependency Agent

**Responsibility:**
Understands project dependencies and setup.

**Tasks:**
- Read `requirements.txt`, `pyproject.toml`, `package.json`, `Dockerfile`, `docker-compose.yml`.
- Explain key dependencies.
- Detect how to run the project.

**Output:**
```text
This project uses FastAPI for the backend, ChromaDB for vector storage, Firebase for persistence, and React for frontend UI.
```

---

### 8.6 Risk and Improvement Agent

**Responsibility:**
Finds technical issues and improvement opportunities.

**Tasks:**
- Identify hardcoded secrets.
- Identify missing error handling.
- Detect large functions.
- Detect missing tests.
- Detect unclear naming.
- Suggest refactoring.
- Suggest production improvements.

**Output:**
```json
{
  "risks": [],
  "quick_fixes": [],
  "future_improvements": []
}
```

---

### 8.7 Documentation Agent

**Responsibility:**
Creates final documentation.

**Tasks:**
- Generate README.
- Generate technical report.
- Generate onboarding guide.
- Generate file-functionality map.

**Output:**
Markdown documentation.

---

### 8.8 Demo Script Agent

**Responsibility:**
Creates a presentation/demo script.

**Tasks:**
- Generate 3-minute demo script.
- Generate 5-minute demo script.
- Generate talking points.
- Explain what to show first, second, third.
- Add Q&A preparation.

**Output:**
```text
Demo Step 1: Open the dashboard and explain the user flow...
Demo Step 2: Upload a file and show how the backend processes it...
```

## 9. Recommended Architecture

### Simple Sequential Version

```text
User uploads codebase
        ↓
Repository Scanner Agent
        ↓
File Understanding Agent
        ↓
Architecture Agent
        ↓
API/Dependency Agent
        ↓
Risk Agent
        ↓
Documentation Agent
        ↓
Demo Script Agent
        ↓
Final Report
```

### Better LangGraph Version

```text
START
  ↓
scan_repository
  ↓
classify_project
  ↓
analyze_files
  ↓
extract_apis
  ↓
analyze_dependencies
  ↓
build_architecture
  ↓
find_risks
  ↓
generate_docs
  ↓
generate_demo_script
  ↓
END
```

## 10. Recommended Tech Stack

### For Fast Workshop MVP

- Python
- Streamlit
- LangChain or LangGraph
- OpenAI / Gemini / Claude API
- Local file parser
- Markdown report output

### For Stronger Version

- Python backend with FastAPI
- LangGraph for agent workflow
- ChromaDB for storing file chunks
- Tree-sitter or Python AST for code parsing
- NetworkX or Mermaid for architecture diagrams
- Streamlit or React frontend
- Docker support

## 11. Folder Structure Suggestion

```text
agentic-codebase-explainer/
│
├── app.py
├── requirements.txt
├── README.md
├── memory.md
│
├── src/
│   ├── agents/
│   │   ├── scanner_agent.py
│   │   ├── file_agent.py
│   │   ├── architecture_agent.py
│   │   ├── api_agent.py
│   │   ├── dependency_agent.py
│   │   ├── risk_agent.py
│   │   ├── documentation_agent.py
│   │   └── demo_agent.py
│   │
│   ├── workflow/
│   │   └── graph.py
│   │
│   ├── parsers/
│   │   ├── file_loader.py
│   │   ├── python_parser.py
│   │   ├── js_parser.py
│   │   └── dependency_parser.py
│   │
│   ├── utils/
│   │   ├── ignore_rules.py
│   │   ├── token_utils.py
│   │   └── markdown_writer.py
│   │
│   └── outputs/
│       └── generated_report.md
│
└── sample_projects/
    └── demo_project/
```

## 12. Initial Implementation Plan

### Phase 1 — Basic Codebase Scanner

Build a function that scans a project folder and returns:

- Folder tree
- File list
- Detected languages
- Important config files
- Ignored files

Ignore folders:

```python
IGNORE_DIRS = {
    ".git", "node_modules", "venv", ".venv", "__pycache__",
    "dist", "build", ".next", ".idea", ".vscode"
}
```

Important file types:

```python
IMPORTANT_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".json",
    ".yml", ".yaml", ".md", ".txt", ".toml"
}
```

---

### Phase 2 — File Summarizer

For each important file:

- Read content
- Truncate safely if too large
- Send to LLM
- Ask for:
  - purpose
  - key functions/classes
  - imports
  - connections
  - importance

---

### Phase 3 — Architecture Builder

Combine all file summaries and ask the LLM:

- What is the architecture?
- What are the main modules?
- What is the execution flow?
- How does data move?
- What external services are used?

---

### Phase 4 — Endpoint Extractor

Detect routes from common patterns:

FastAPI:
```python
@app.get(...)
@router.post(...)
```

Flask:
```python
@app.route(...)
@blueprint.route(...)
```

Express:
```javascript
app.get(...)
router.post(...)
```

Output route table.

---

### Phase 5 — Risk Analyzer

Ask the LLM to inspect summaries and detect:

- Hardcoded secrets
- Missing validation
- Missing tests
- Large files
- Unclear architecture
- Poor error handling
- Security risks
- Scalability risks

---

### Phase 6 — Documentation Generator

Generate:

- README.md
- Architecture explanation
- File map
- Demo script
- Improvement roadmap

## 13. Core Features

### Must-Have Features

- Upload/select codebase
- Generate folder tree
- Analyze important files
- Generate architecture summary
- Generate file-functionality map
- Generate demo script
- Generate improvement suggestions
- Export as Markdown

### Good-to-Have Features

- Mermaid architecture diagram
- API endpoint table
- Dependency explanation
- “Explain like beginner” mode
- “Interview explanation” mode
- “Professor demo explanation” mode
- Download report
- Ask follow-up questions using RAG over codebase

### Advanced Features

- GitHub repo URL ingestion
- Commit history summarization
- PR review agent
- Test generation agent
- Refactoring suggestion agent
- Security scanner agent
- Deployment readiness checker
- Multi-repo architecture analyzer

## 14. Example Final Report Structure

```markdown
# Codebase Analysis Report

## 1. Project Overview

## 2. Detected Tech Stack

## 3. Folder Structure

## 4. File Functionality Map

| File | Purpose | Importance |
|---|---|---|

## 5. Main Architecture

## 6. Execution Flow

## 7. API Endpoints

| Method | Endpoint | File | Purpose |
|---|---|---|---|

## 8. Data Flow

## 9. Dependencies

## 10. Risks and Issues

## 11. Suggested Improvements

## 12. Demo Script

## 13. Future Roadmap
```

## 15. Example Prompt for File Understanding Agent

```text
You are a senior software engineer analyzing a source code file.

Given the file path and file content, explain the file clearly.

Return the answer in this JSON format:
{
  "file_path": "",
  "purpose": "",
  "key_components": [],
  "important_functions": [],
  "external_dependencies": [],
  "internal_dependencies": [],
  "how_it_connects": "",
  "importance": "low | medium | high",
  "beginner_explanation": ""
}

Rules:
- Be specific.
- Do not invent functionality.
- If something is unclear, say "unclear from this file alone".
- Keep the explanation useful for documentation and demo preparation.
```

## 16. Example Prompt for Architecture Agent

```text
You are a software architecture analyst.

You are given summaries of multiple files from a codebase.

Create a clear architecture explanation.

Include:
1. Project type
2. Main modules
3. User flow
4. Backend/frontend/database connections
5. External services
6. Data flow
7. Execution flow
8. Architecture diagram in Mermaid syntax
9. Beginner-friendly explanation

Rules:
- Use only the provided file summaries.
- Do not invent missing services.
- Clearly mention uncertainty.
- Make it suitable for a project demo.
```

## 17. Example Prompt for Risk Agent

```text
You are a senior code reviewer and production-readiness auditor.

Analyze the project summaries and identify risks.

Find:
1. Security risks
2. Maintainability issues
3. Missing tests
4. Missing documentation
5. Error handling gaps
6. Scalability limitations
7. Deployment risks
8. Quick fixes
9. Long-term improvements

Rules:
- Be practical.
- Do not exaggerate.
- Prioritize issues by severity.
- Explain why each issue matters.
```

## 18. Example Prompt for Demo Script Agent

```text
You are helping a student/developer present a software project.

Create a 5-minute demo script from the project analysis.

Include:
1. Opening explanation
2. Problem statement
3. Architecture explanation
4. Live demo steps
5. Key technical highlights
6. Challenges solved
7. Future improvements
8. Expected Q&A questions

Tone:
- Clear
- Confident
- Beginner-friendly
- Suitable for university or technical workshop presentation
```

## 19. Streamlit MVP UI Plan

### Sidebar

- Upload zip file
- Select analysis mode:
  - Quick
  - Detailed
  - Demo preparation
  - Documentation generation
- Select output:
  - Report
  - README
  - Demo script
  - Improvement plan

### Main Page

Sections:

1. Project upload
2. Detected project summary
3. File map
4. Architecture
5. API endpoints
6. Risks
7. Demo script
8. Download report

## 20. Suggested First Version Without LangGraph

Start simple. Use normal Python functions.

```text
scan_project()
analyze_files()
extract_endpoints()
analyze_dependencies()
generate_architecture()
generate_risk_report()
generate_demo_script()
write_markdown_report()
```

After the simple version works, convert it into LangGraph nodes.

## 21. Suggested LangGraph State

```python
from typing import TypedDict, List, Dict, Any

class CodebaseState(TypedDict):
    project_path: str
    folder_tree: str
    files: List[Dict[str, Any]]
    file_summaries: List[Dict[str, Any]]
    endpoints: List[Dict[str, Any]]
    dependencies: Dict[str, Any]
    architecture: str
    risks: List[Dict[str, Any]]
    demo_script: str
    final_report: str
```

## 22. Suggested LangGraph Nodes

```python
def scan_repository_node(state):
    ...

def analyze_files_node(state):
    ...

def extract_endpoints_node(state):
    ...

def analyze_dependencies_node(state):
    ...

def build_architecture_node(state):
    ...

def find_risks_node(state):
    ...

def generate_docs_node(state):
    ...

def generate_demo_script_node(state):
    ...
```

## 23. Example Mermaid Diagram Output

```mermaid
flowchart TD
    A[User uploads codebase] --> B[Repository Scanner Agent]
    B --> C[File Understanding Agent]
    C --> D[Architecture Agent]
    C --> E[API Endpoint Agent]
    C --> F[Dependency Agent]
    D --> G[Risk Agent]
    E --> G
    F --> G
    G --> H[Documentation Agent]
    H --> I[Demo Script Agent]
    I --> J[Final Markdown Report]
```

## 24. Evaluation Criteria

To show this is a strong project, evaluate it using:

1. Accuracy of file summaries
2. Completeness of architecture explanation
3. Correctness of API endpoint extraction
4. Usefulness of demo script
5. Quality of improvement suggestions
6. Time saved compared to manual documentation
7. Human rating from developer/user

## 25. Possible Demo Codebase Choices

Use one of these:

1. A small Flask/FastAPI project
2. Your LLM Tutor project
3. Your LISA demo project
4. A simple React + FastAPI app
5. A small open-source GitHub repo

For the workshop, do not start with a huge project. Use a small or medium project so the output is clean and fast.

## 26. What Makes This Project Impressive

- It solves a real developer problem.
- It uses multiple agents with clear responsibilities.
- It generates practical outputs, not just chat answers.
- It can be extended into a serious product.
- It connects with documentation, onboarding, code review, and demo preparation.
- It is very useful for students and engineers.
- It can be shown in interviews as an AI engineering portfolio project.

## 27. Future Expansion Ideas

### 27.1 Codebase Q&A

After generating the report, allow the user to ask:

- “Where is authentication handled?”
- “Which file should I modify to add a new route?”
- “How does upload work?”
- “Where is the database used?”

Use RAG over code chunks.

### 27.2 PR Review Agent

Analyze changed files in a pull request and generate:

- Summary of changes
- Risk assessment
- Test suggestions
- Review comments

### 27.3 Test Generator Agent

Generate unit tests for selected functions.

### 27.4 Refactoring Agent

Suggest cleaner architecture and split large files.

### 27.5 Security Agent

Detect hardcoded keys, unsafe routes, missing validation, and insecure configs.

### 27.6 Deployment Agent

Read Dockerfile and deployment configs and explain how to deploy.

## 28. First GitHub README Pitch

```markdown
# Agentic Codebase Explainer

An Agentic AI tool that analyzes a software codebase and automatically generates architecture documentation, file-functionality maps, API endpoint summaries, risk analysis, and demo scripts.

## Features

- Codebase scanning
- Multi-agent file analysis
- Architecture explanation
- API endpoint extraction
- Dependency analysis
- Risk and improvement suggestions
- Demo script generation
- Markdown report export

## Tech Stack

- Python
- Streamlit
- LangGraph
- LLM API
- Markdown export

## Use Cases

- Project demo preparation
- Developer onboarding
- Codebase documentation
- Handover reports
- Technical interview preparation
```

## 29. Development Priority

Build in this order:

1. Local folder scanner
2. File filtering and tree generator
3. LLM-based file summarizer
4. Markdown report generator
5. Architecture prompt
6. Demo script prompt
7. Endpoint extractor
8. Risk analyzer
9. Streamlit UI
10. LangGraph conversion

## 30. Minimum Working Demo Checklist

Before the workshop, the project should be able to:

- [ ] Accept a folder path or zip upload
- [ ] Ignore unnecessary folders
- [ ] Generate folder tree
- [ ] Analyze at least 5 important files
- [ ] Create file-functionality map
- [ ] Generate architecture summary
- [ ] Generate demo script
- [ ] Export final report as Markdown

## 31. Strong Workshop Explanation

Use this explanation:

> I am building an Agentic Codebase Explainer and Demo Generator. The idea is to help students and developers quickly understand a codebase and prepare documentation or demos. Instead of using one large prompt, I split the work across specialized agents: a repository scanner, file understanding agent, architecture agent, API extraction agent, risk analysis agent, documentation agent, and demo script agent. The system takes a project folder as input and generates a structured report explaining what the project does, how the files connect, what APIs exist, what risks are present, and how to present the project in a demo.

## 32. Final Project Vision

The long-term vision is to create an AI engineering assistant that can understand a project like a senior developer and help with:

- Documentation
- Onboarding
- Demo preparation
- Code review
- Refactoring
- Testing
- Deployment readiness
- Architecture explanation

This can become a strong portfolio project for AI Engineer, Data Engineer, and Software Engineer roles.
