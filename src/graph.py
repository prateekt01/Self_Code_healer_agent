"""LangGraph workflow: coder -> runner -> (retry | end)."""
import os

from langgraph.graph import END, START, StateGraph

from src.llm_client import get_llm
from src.prompts import build_fix_prompt, extract_code_block
from src.state import AgentState
from src.tools.executor import run_code


def coder_node(state: AgentState) -> dict:
    """Ask the LLM for a corrected version of the code."""
    prompt = build_fix_prompt(state["code"], state["error"])
    response = get_llm().invoke(prompt)
    new_code = extract_code_block(response.content)
    iteration = state["iteration"] + 1
    summary = f"Attempt {iteration}: LLM proposed a fix ({len(new_code.splitlines())} lines)"
    return {"code": new_code, "iteration": iteration, "history": state["history"] + [summary]}


def runner_node(state: AgentState) -> dict:
    """Run the current code and record the outcome."""
    result = run_code(state["code"])
    passed = result["returncode"] == 0
    error = ""
    if not passed:
        error = result["stderr"] or result["stdout"] or f"Exit code {result['returncode']}"
    last_line = error.strip().splitlines()[-1] if error.strip() else ""
    status = "passed" if passed else f"failed: {last_line}"
    summary = f"Run {state['iteration']}: {status}"
    return {"passed": passed, "error": error, "history": state["history"] + [summary]}


def route_after_run(state: AgentState) -> str:
    """Decide what happens after a run."""
    if state["passed"]:
        return "success"
    if state["iteration"] >= int(os.getenv("MAX_RETRIES", "3")):
        return "give_up"
    return "retry"


def build_graph():
    """Build and compile the self-healing graph."""
    graph = StateGraph(AgentState)
    graph.add_node("coder_node", coder_node)
    graph.add_node("runner_node", runner_node)
    graph.add_edge(START, "coder_node")
    graph.add_edge("coder_node", "runner_node")
    graph.add_conditional_edges(
        "runner_node",
        route_after_run,
        {"success": END, "give_up": END, "retry": "coder_node"},
    )
    return graph.compile()
