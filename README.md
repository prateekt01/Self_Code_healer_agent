<div align="center">

# 🩹 Self-Healing Code Agent

**Your Python script crashes. The agent reads the error, fixes it, audits the fix and runs it again.**

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-StateGraph-1C3C3C?logo=langchain&logoColor=white)
![OpenRouter](https://img.shields.io/badge/OpenRouter-Free%20models-6467F2)
![Tests](https://img.shields.io/badge/pytest-13%20passed-brightgreen?logo=pytest&logoColor=white)
![Cost](https://img.shields.io/badge/Cost-Free-success)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)

</div>

---

## 📖 What is this?

Self-Healing Code Agent detects Python runtime errors and asks an LLM for a fix, inside a cyclic **LangGraph** workflow. Every suggested fix passes a static security audit before it runs. A backup is made before any file is overwritten. It is built entirely on free tools.

## ✨ Key Features

- 🔁 **Cyclic repair loop** that retries until the code passes or `MAX_RETRIES` is reached
- 🛡️ **AST security audit** that rejects risky code before execution
- ⏱️ **Timed execution** in a `subprocess` with a 10 second limit
- 🔀 **Model fallback** with automatic retry on HTTP 429 and API errors
- 💾 **Automatic `.bak` backup** and restore
- ✅ **13 unit tests** with `pytest`

## 🧠 Architecture & Workflow

```mermaid
flowchart TD
    START([START]) --> coder[coder_node]
    coder --> audit{route_after_code<br/>AST audit}
    audit -- safe --> runner[runner_node]
    audit -- "unsafe, iteration < MAX_RETRIES" --> coder
    audit -- "unsafe, retries exhausted" --> giveup([END: give up])
    runner --> result{route_after_run}
    result -- passed --> success([END: success])
    result -- "failed, iteration < MAX_RETRIES" --> coder
    result -- "retries exhausted" --> giveup
```

- **`coder_node`** sends the code and error to the LLM and extracts the fixed code.
- **`route_after_code`** blocks unsafe code, so it never reaches the runner.
- **`runner_node`** executes the audited code and captures the result.
- **`route_after_run`** ends on success, otherwise loops back with the new error.

## 🔐 Security

| Check | Details |
|---|---|
| Forbidden imports | `os`, `subprocess`, `socket`, `shutil`, `sys`, `pathlib`, `importlib` |
| Dangerous calls | `eval`, `exec`, `compile`, `__import__`, `open` |
| Syntax errors | Detected with `ast.parse` |
| File safety | `.bak` backup before overwriting |
| Loop safety | `MAX_RETRIES=3` by default |

> ⚠️ **Limitation:** a static AST blocklist reduces risk but is not a full sandbox. Run only code you trust, or use an isolated VM or container. Your code and error messages are sent to OpenRouter, so do not include secrets.

## 📂 Project Structure

```text
self_healing_code_agent/
├── main.py                  # CLI entry point: python main.py [file.py]
├── pytest.ini               # Pytest config
├── requirements.txt         # Dependencies
├── .env.example             # OPENROUTER_API_KEY, OPENROUTER_MODEL, MAX_RETRIES
├── .gitignore
├── src/
│   ├── state.py             # AgentState (code, error, iteration, passed, history)
│   ├── llm_client.py        # ChatOpenAI client + invoke_with_fallback
│   ├── prompts.py           # build_fix_prompt, extract_code_block
│   ├── graph.py             # LangGraph wiring + audit routing
│   └── tools/
│       ├── executor.py      # run_code(code, timeout=10)
│       ├── file_manager.py  # read, write, backup, restore
│       └── security_audit.py# audit_code(code)
└── tests/
    ├── test_tools.py        # 10 tests
    └── test_llm_fallback.py # 3 tests
```

## 🛠️ Tech Stack

| Purpose | Tool |
|---|---|
| 🐍 Language | Python 3.12+ (tested on 3.14) |
| 🕸️ Orchestration | LangGraph (`StateGraph`, conditional edges) |
| 🤖 LLM provider | OpenRouter via `langchain-openai` |
| 🆓 Models | `openrouter/free`, fallback `z-ai/glm-5.3:free` |
| ▶️ Execution | `subprocess` (`sys.executable -c`) |
| 🛡️ Security | `ast` |
| ⚙️ Config | `python-dotenv` |
| 🧪 Testing | `pytest` |

## 📸 Screenshots / Demo

### Agent fixing a bug
![Terminal demo](assets/terminal-demo.png)

### Test suite
![Pytest results](assets/pytest-passed.png)

## 🚀 Installation & Setup (Windows PowerShell)

```powershell
git clone https://github.com/prabhattripathi9351/Self_Code_healer_agent.git
cd Self_Code_healer_agent

python -m venv venv
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and add your [OpenRouter](https://openrouter.ai/) API key:

```env
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=openrouter/free
MAX_RETRIES=3
```

## 💻 Usage

```powershell
# Run with the default input
python main.py

# Fix your own script
python main.py my_script.py

# Roll back to the backup
copy my_script.py.bak my_script.py
```

## 🧪 Testing

```powershell
pytest -v
```

Expected result: **13 passed**.

## 🩺 Troubleshooting: Windows Smart App Control

Smart App Control may block compiled DLLs used by packages such as `jiter` or `orjson`. You can:

1. Create the virtual environment with Python 3.12: `py -3.12 -m venv venv`
2. If it is still blocked, use a pure-Python shim for the affected package.

## 👥 Team & Contributors

| Member | Role | Contributions |
|---|---|---|
| [Prabhat Tripathi](https://github.com/prabhattripathi9351) | Team Head | LangGraph core workflow, OpenRouter integration, prompts, AST audit and file integration |
| [Prateek](https://github.com/prateekt01) | Teammate | Execution and file tools, AST security audit, LLM fallback, pytest suite |

Main repository: [prateekt01/Self_Code_healer_agent](https://github.com/prateekt01/Self_Code_healer_agent)

## 📄 License

Free to use for learning. Built entirely with free tools.
