"""LangGraph workflow: coder (+ security audit) -> runner -> (retry | end)."""
import os

from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph

from src.llm_client import get_llm
from src.prompts import build_fix_prompt, extract_code_block
from src.state import AgentState
from src.tools.executor import run_code
from src.tools.security_audit import audit_code

# invoke_with_fallback may not be merged yet, so treat it as optional.
try:
    from src.llm_client import invoke_with_fallback
except ImportError:
    invoke_with_fallback = None

# Marks an audit rejection in state["error"], so AgentState needs no new key.
AUDIT_PREFIX = "Security audit failed: "


def _max_retries() -> int:
    return int(os.getenv("MAX_RETRIES", "3"))


def _call_llm(messages: list) -> str:
    """Call the LLM (with fallback if available) and return the reply text."""
    if invoke_with_fallback is not None:
        response = invoke_with_fallback(messages)
    else:
        response = get_llm().invoke(messages)
    # Accept either a message object or a plain string.
    return getattr(response, "content", response)


def coder_node(state: AgentState) -> dict:
    """Ask the LLM for a fix and audit it before it can be run."""
    prompt = build_fix_prompt(state["code"], state["error"])
    new_code = extract_code_block(_call_llm([HumanMessage(content=prompt)]))
    iteration = state["iteration"] + 1

    safe, reason = audit_code(new_code)
    if not safe:
        # Keep the previous code: rejected code must never reach the runner.
        return {
            "error": f"{AUDIT_PREFIX}{reason}",
            "passed": False,
            "iteration": iteration,
            "history": state["history"] + [f"Attempt {iteration}: rejected by audit ({reason})"],
        }

    return {
        "code": new_code,
        "error": "",  # clear any earlier audit rejection
        "iteration": iteration,
        "history": state["history"] + [f"Attempt {iteration}: fix passed security audit"],
    }


def runner_node(state: AgentState) -> dict:
    """Run the audited code and record the outcome."""
    result = run_code(state["code"], timeout=10)
    passed = result["returncode"] == 0
    error = ""
    if not passed:
        error = result["stderr"] or result["stdout"] or f"Exit code {result['returncode']}"
    status = "passed" if passed else f"failed: {(error.strip().splitlines() or ['unknown'])[-1]}"
    return {
        "passed": passed,
        "error": error,
        "history": state["history"] + [f"Run {state['iteration']}: {status}"],
    }


def route_after_code(state: AgentState) -> str:
    """Safe code goes to the runner; rejected code is retried or abandoned."""
    if not state["error"].startswith(AUDIT_PREFIX):
        return "run"
    return "give_up" if state["iteration"] >= _max_retries() else "retry"


def route_after_run(state: AgentState) -> str:
    """Stop on success or exhausted retries, otherwise try again."""
    if state["passed"]:
        return "success"
    return "give_up" if state["iteration"] >= _max_retries() else "retry"


def build_graph():
    """Build and compile the self-healing graph."""
    graph = StateGraph(AgentState)
    graph.add_node("coder_node", coder_node)
    graph.add_node("runner_node", runner_node)
    graph.add_edge(START, "coder_node")
    graph.add_conditional_edges(
        "coder_node",
        route_after_code,
        {"run": "runner_node", "retry": "coder_node", "give_up": END},
    )
    graph.add_conditional_edges(
        "runner_node",
        route_after_run,
        {"success": END, "give_up": END, "retry": "coder_node"},
    )
    return graph.compile()