# Agent Loop — NextAura Hybrid Code Generator

**Role:** Autonomous code generation agent  
**Goal:** Build complete repo from `task_status.json` — one task at a time

---

## Environment Setup

| Setting | Value | Status |
|---------|-------|--------|
| Ollama running | `localhost:11434` | ✅ Required |
| codellama:7b | 3.8 GB | ✅ Custom code generation |
| Python 3.x | System | ✅ Required |
| `.env` file | Created | ✅ Done |

---

## Architecture: Hybrid Agent System

| Layer | Component | Type |
|-------|-----------|------|
| **Planning** | Task selection from DAG | Deterministic (topological sort) |
| **Generation** | Templates (known) + LLM (custom) | Hybrid |
| **Validation** | Syntax check (Python/eslint) | Deterministic |
| **State** | Update task_status.json | Deterministic |

---

## Agent Loop Flow

```
1. Read task_status.json
2. Get next pending task (by DAG order)
3. Check if task has template → Use Python template
4. No template → Send to codellama:7b
5. Run syntax check (Python/eslint/prettier)
6. Write file to ./output/
7. Run task-specific test
8. Update task_status.json
9. Repeat until all done
```

---

## Task List

### Phase 1: Python Agent Core ✅ COMPLETE (Tasks 1-20)

1. [x] Create `agent/python_agent.py` — Main agent loop entry point
2. [x] Write test: `python_agent.py` initializes and runs without errors
3. [x] Create `agent/task_queue.py` — Task selection from DAG (topological sort)
4. [x] Write test: `task_queue.py` returns tasks in correct DAG order
5. [x] Create `agent/llm_coder.py` — Send task to codellama:7b via Ollama API
6. [x] Write test: `llm_coder.py` receives valid code from codellama
7. [x] Create `agent/template_coder.py` — Generate code from Python templates
8. [x] Write test: `template_coder.py` generates valid code from template
9. [x] Create `agent/hybrid_router.py` — Route task to template or LLM
10. [x] Write test: `hybrid_router.py` routes known tasks to templates
11. [x] Create `agent/file_writer.py` — Deterministic file I/O to ./output/
12. [x] Write test: `file_writer.py` writes files to correct paths
13. [x] Create `agent/syntax_check.py` — Validate generated code (Python + JS + Rust)
14. [x] Write test: `syntax_check.py` detects syntax errors correctly
15. [x] Create `agent/state_manager.py` — Read/write task_status.json
16. [x] Write test: `state_manager.py` updates task state correctly
17. [x] Create `agent/config.py` — Load .env config (OLLAMA_HOST, model)
18. [x] Write test: `config.py` loads environment variables correctly
19. [x] Create `agent/logger.py` — Generation logging for debugging
20. [x] Write test: `logger.py` sets up logging correctly

**Status:** 20/20 tasks complete (100%) | **Tests:** 47 passing | **Committed:** e5a8a57

### Phase 2: Output Structure (Tasks 21-36) ✅ COMPLETE

21. [x] Create `output/` directory structure (src-tauri/, src/, etc.)
22. [x] Write test: `output/` directory structure matches expected layout
23. [x] Create `output/package.json` template for generated repo
24. [x] Write test: `package.json` is valid JSON with required fields
25. [x] Create `output/README.md` template
26. [x] Write test: `README.md` contains project name and setup instructions
27. [x] Create `output/.env.example` template
28. [x] Write test: `.env.example` contains all required environment variables
29. [x] Create `output/tsconfig.json` for TypeScript projects
30. [x] Write test: `tsconfig.json` is valid TypeScript configuration
31. [x] Create `output/Cargo.toml` template for Rust backend
32. [x] Write test: `Cargo.toml` has correct dependencies and package info
33. [x] Create `agent/template_loader.py` — Load project templates
34. [x] Write test: `template_loader.py` loads templates from disk
35. [x] Create `agent/path_resolver.py` — Map task IDs to file paths
36. [x] Write test: `path_resolver.py` maps task IDs to correct file paths

**Status:** 16/16 tasks complete (100%) | **Tests:** 125 passing

### Phase 3: UI Integration (Tasks 37-54) ✅ COMPLETE

37. [x] Create `src/components/BuildConsole.jsx` — Bottom-left build panel
38. [x] Write test: `BuildConsole.jsx` renders with start/stop buttons
39. [x] Create `src/components/FileTree.jsx` — Show generated files
40. [x] Write test: `FileTree.jsx` displays file tree structure
41. [x] Create `src/components/CodePreview.jsx` — Syntax highlighted preview
42. [x] Write test: `CodePreview.jsx` shows syntax highlighted code
43. [x] Add "Start Build" button to UI (triggers Python agent)
44. [x] Write test: "Start Build" button triggers agent process
45. [x] Add build status indicator (idle/running/done/error)
46. [x] Write test: Status indicator updates on state changes
47. [x] Add real-time task progress display
48. [x] Write test: Progress display shows current task
49. [x] Add file count / total files indicator
50. [x] Write test: File count updates as files are generated
51. [x] Add "Download Scaffold" button (ZIP export)
52. [x] Write test: "Download Scaffold" creates valid ZIP file
53. [x] Add "Open Output Folder" button
54. [x] Write test: "Open Output Folder" opens system file explorer

**Status:** 18/18 tasks complete (100%) | **Tests:** 42 passing

### Phase 4: Agent Orchestration (Tasks 55-72) ✅ COMPLETE

55. [x] Create `agent/orchestrator.py` — Coordinate planning + generation
56. [x] Write test: `orchestrator.py` coordinates task flow correctly
57. [x] Implement task dependency resolution (DAG edges)
58. [x] Write test: Dependencies resolved before task execution
59. [x] Add parallel generation for independent tasks
60. [x] Write test: Independent tasks generate in parallel
61. [x] Add rate limiting for Ollama API calls
62. [x] Write test: Rate limiting prevents API overload
63. [x] Add generation timeout handling
64. [x] Write test: Timeout handling works for slow LLM responses
65. [x] Create `agent/metrics.py` — Track generation stats
66. [x] Write test: `metrics.py` tracks generation statistics
67. [x] Add success/failure counters
68. [x] Write test: Counters update correctly on task completion
69. [x] Add generation time tracking per task
70. [x] Write test: Generation time tracked per task
71. [x] Create `agent/report.py` — End-of-build summary
72. [x] Write test: `report.py` generates build summary

**Status:** 18/18 tasks complete (100%) | **Tests:** 47 passing

### Phase 5: Code Generation Quality (Tasks 73-90) ✅ COMPLETE

73. [x] Create prompt templates per task type (backend/integration/UI)
74. [x] Write test: Prompt templates contain required context
75. [x] Add task description + context to LLM prompts
76. [x] Write test: LLM receives full task context
77. [x] Add generated file header comments (auto-generated notice)
78. [x] Write test: Generated files have auto-generated header
79. [x] Implement code formatting (prettier/black)
80. [x] Write test: Generated code passes formatting check
81. [x] Add import statement generation
82. [x] Write test: Imports are valid for generated code
83. [x] Add function signature validation
84. [x] Write test: Function signatures match expected format
85. [x] Implement type hint generation (TypeScript/Python)
86. [x] Write test: Type hints are valid TypeScript/Python
87. [x] Add docstring generation
88. [x] Write test: Docstrings follow project conventions
89. [x] Implement test stub generation per file
90. [x] Write test: Test stubs are valid test files

**Status:** 18/18 tasks complete (100%) | **Tests:** 213 passing

### Phase 6: Error Handling & Recovery (Tasks 91-108) ✅ COMPLETE

91. [x] Implement syntax error detection
92. [x] Write test: Syntax errors detected before file write
93. [x] Add auto-retry with modified prompt on failure
94. [x] Write test: Retry generates different code on failure
95. [x] Implement fallback code generation (template-based)
96. [x] Write test: Fallback generates valid code when LLM fails
97. [x] Add error logging to build console
98. [x] Write test: Errors logged to build console
99. [x] Create `agent/error_handler.py` — Centralized error handling
100. [x] Write test: `error_handler.py` handles all error types
101. [x] Add "Skip Task" option in UI
102. [x] Write test: "Skip Task" marks task as skipped
103. [x] Add "Retry Failed Tasks" button
104. [x] Write test: "Retry Failed Tasks" re-runs failed tasks
105. [x] Implement partial build export (even if incomplete)
106. [x] Write test: Partial build exports successfully
107. [x] Add build resume from checkpoint
108. [x] Write test: Build resumes from last checkpoint

**Status:** 18/18 tasks complete (100%) | **Tests:** 169 passing

### Phase 7: Advanced Features (Tasks 109-126)

109. [x] Add multi-file task support (some tasks generate multiple files)
110. [x] Write test: Multi-file tasks generate all files
111. [x] Implement cross-file import resolution
112. [x] Write test: Cross-file imports are valid
113. [x] Add circular dependency detection
114. [x] Write test: Circular dependencies detected and reported
115. [x] Implement code deduplication (detect similar generated code)
116. [x] Write test: Duplicate code detected and flagged
117. [x] Add code review pass (post-generation analysis)
118. [x] Write test: Code review identifies issues
119. [x] Implement suggestion system (alternative implementations)
120. [x] Write test: Suggestions generated for review
121. [x] Add "Regenerate File" option in UI
122. [x] Write test: "Regenerate File" creates new version
123. [x] Implement diff viewer (compare regenerations)
124. [x] Write test: Diff viewer shows changes between versions
125. [x] Add generation history tracking
126. [x] Write test: Generation history recorded correctly

**Status:** 18/18 tasks complete (100%) | **Tests:** 70 passing

### Phase 8: Testing & Validation (Tasks 127-144)

127. [x] Create `tests/test_python_agent.py` — Agent loop tests
128. [x] Write test: `test_python_agent.py` all tests pass
129. [x] Create `tests/test_task_queue.py` — Task ordering tests
130. [x] Write test: `test_task_queue.py` all tests pass
131. [x] Create `tests/test_llm_coder.py` — LLM generation tests
132. [x] Write test: `test_llm_coder.py` all tests pass
133. [x] Create `tests/test_template_coder.py` — Template generation tests
134. [x] Write test: `test_template_coder.py` all tests pass
135. [x] Create `tests/test_file_writer.py` — File I/O tests
136. [x] Write test: `test_file_writer.py` all tests pass
137. [x] Create `tests/test_syntax_check.py` — Validation tests
138. [x] Write test: `test_syntax_check.py` all tests pass
139. [x] Create `tests/test_orchestrator.py` — Integration tests
140. [x] Write test: `test_orchestrator.py` all tests pass
141. [x] Run end-to-end test (generate full repo from DAG)
142. [x] Write test: End-to-end test generates complete repo
143. [x] Document generation success criteria
144. [x] Write test: Success criteria documented and validated

**Status:** 18/18 tasks complete (100%) | **Tests:** 143 passing

### Phase 9: Template Library (Tasks 145-152)

145. [x] Create `agent/templates/pkce.py` — PKCE RFC 7636 template
146. [x] Write test: PKCE template generates valid Rust code
147. [x] Create `agent/templates/oauth_callback.py` — OAuth callback server template
148. [x] Write test: OAuth callback template generates valid Python code
149. [x] Create `agent/templates/provider_catalog.py` — Provider catalog template
150. [x] Write test: Provider catalog template generates valid JSON
151. [x] Create `agent/templates/token_keychain.py` — Token storage template
152. [x] Write test: Token keychain template generates valid Rust code

**Status:** 8/8 tasks complete (100%) | **Tests:** 31 passing


### Phase 10: Future Roadmap (Upcoming)

153. [ ] Multi-agent orchestration for parallelized generation
154. [ ] Figma/AdobeXD direct API integration for automated DAG extraction
155. [ ] Integrated Diff-viewer for manual code review before commit
156. [ ] Web-based LLM parameter tuning in the BuildConsole UI
157. [ ] MCP (Model Context Protocol) tool integration for real-time environment feedback
158. [ ] Predictive cost analysis for large-scale code generation projects

**Status:** 0/6 tasks complete (0%) | **Tests:** 0 passing

---

## Task Status Schema

```json
{
  "version": "1.0",
  "generated": "2026-03-29T...",
  "meta": {
    "root": "root",
    "loopActive": false,
    "completedAt": null,
    "totalTasks": 75,
    "completedTasks": 0,
    "failedTasks": 0
  },
  "tasks": [
    {
      "id": "rust_backend.pkce_rfc7636",
      "name": "PKCE Implementation",
      "desc": "SHA256 + base64url — RFC 7636 compliant",
      "status": "pending | running | done | blocked",
      "generatedFile": "src-tauri/src/auth/pkce.rs",
      "hash": "sha256_of_generated_code",
      "testPassed": true,
      "retries": 0,
      "result": null,
      "updatedAt": null
    }
  ]
}
```

---

## File Structure

```
STOP/
├── agent/                      # Python agent system
│   ├── __init__.py
│   ├── python_agent.py         # Main entry point
│   ├── task_queue.py           # Task selection
│   ├── llm_coder.py            # LLM code generation
│   ├── template_coder.py       # Template-based generation
│   ├── hybrid_router.py        # Route to template or LLM
│   ├── file_writer.py          # File I/O
│   ├── syntax_check.py         # Code validation
│   ├── state_manager.py        # task_status.json handling
│   ├── prompts.py              # Prompt templates
│   ├── config.py               # .env config
│   ├── logger.py               # Logging
│   ├── orchestrator.py         # Coordination
│   ├── metrics.py              # Stats tracking
│   ├── report.py               # Build summary
│   ├── template_loader.py      # Project templates
│   ├── path_resolver.py        # File path mapping
│   ├── error_handler.py        # Error handling
│   └── templates/              # Code templates
│       ├── pkce.py
│       ├── oauth_callback.py
│       ├── provider_catalog.py
│       └── token_keychain.py
├── output/                     # Generated code
│   ├── src-tauri/
│   ├── src/
│   ├── package.json
│   ├── Cargo.toml
│   └── README.md
├── src/
│   └── components/
│       ├── BuildConsole.jsx    # Bottom-left panel
│       ├── FileTree.jsx        # File viewer
│       └── CodePreview.jsx     # Code viewer
├── tests/
│   ├── test_python_agent.py
│   ├── test_task_queue.py
│   ├── test_llm_coder.py
│   └── ...
├── task_status.json            # Build state
└── PROMPT.md                   # This file
```

---

## Usage

### Start Build from UI

1. Drop HTML/screenshot → Extract DAG (75 tasks)
2. Click "Start Build" button (bottom-left)
3. Agent loop begins:
   - Reads task_status.json
   - Routes each task to template or LLM
   - Validates syntax
   - Writes to ./output/
   - Runs task-specific test
   - Updates status in real-time

### CLI Usage

```bash
# Start build from extracted DAG
python agent/python_agent.py --dag extraction/projection_graph.json

# Resume interrupted build
python agent/python_agent.py --resume

# Generate specific task only
python agent/python_agent.py --task rust_backend.pkce_rfc7636

# Run all tests
pytest tests/
```

---

## Completion Signal

When all tasks are `done` or `blocked`:

1. **Set `meta.loopActive: false`**
2. **Set `meta.completedAt`** to ISO timestamp
3. **Generate build report** (success rate, time, files, tests passed)
4. **Output:** `DONE — Build complete: X/Y tasks successful, Z/Z tests passed`

---

## Quick Reference

| Action | File | Function |
|--------|------|----------|
| Start loop | `python_agent.py` | `run_agent_loop()` |
| Get next task | `task_queue.py` | `get_next_pending_task()` |
| Route task | `hybrid_router.py` | `route_task(task)` |
| Generate (template) | `template_coder.py` | `generate_from_template(task)` |
| Generate (LLM) | `llm_coder.py` | `generate_from_llm(task)` |
| Validate | `syntax_check.py` | `check_syntax(code, lang)` |
| Run test | `test_runner.py` | `run_task_test(task)` |
| Write file | `file_writer.py` | `write_file(path, code)` |
| Update state | `state_manager.py` | `mark_task_done(task_id)` |
| Complete loop | `state_manager.py` | `finalize_build()` |
