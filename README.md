# Zilnay AI Agent Chat

A modular AI agent chat application with CLI and web interfaces, a pluggable tool system, and conversation memory. Built entirely with the Python standard library.

## Architecture

```
zilnay/
  __init__.py        - Package initialization and version
  __main__.py        - CLI entry point (argparse)
  agent/
    base.py          - Core Agent class with conversation pipeline
    memory.py        - ConversationMemory with serialization
    response.py      - ResponseEngine with pattern matching
  tools/
    base.py          - Abstract Tool class and ToolRegistry
    calculator.py    - Basic math operations
    datetime_tool.py - Current date/time info
    notes.py         - In-memory note storage
  ui/
    cli.py           - Async CLI with ANSI colors and commands
    web.py           - Web UI using http.server
tests/
  conftest.py        - Shared pytest fixtures
  test_agent.py      - Agent class tests
  test_memory.py     - Memory system tests
  test_tools.py      - Tool system tests
  test_response.py   - Response engine tests
```

## Usage

### CLI Mode (default)

```bash
python3 -m zilnay
```

### Web Mode

```bash
python3 -m zilnay --mode web --port 8080
```

Then open http://localhost:8080 in your browser.

### CLI Commands

- `/help` - Show available commands
- `/tools` - List available tools
- `/history` - Show conversation history
- `/clear` - Clear conversation history
- `/quit` - Exit the application

### Tool Invocation

The agent can detect when you want to use a tool:

- "calculate 2 + 3" - Uses the calculator tool
- "what time is it" - Uses the datetime tool
- "save a note titled hello with content world" - Uses the notes tool

> **Note:** Notes are stored in memory only and will be lost when the application exits.

## Development

### Running Tests

```bash
python3 -m pytest tests/ -v
```

### Verifying Syntax

```bash
python3 -m py_compile zilnay/__init__.py
```

## Requirements

- Python 3.9+
- No external dependencies
