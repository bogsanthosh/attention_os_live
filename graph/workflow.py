from langgraph.graph import StateGraph, END
from graph.state import AttentionState
from graph.nodes import intent_detection_node, suggestion_node


def build_graph():
    graph = StateGraph(AttentionState)

    graph.add_node("intent_detection", intent_detection_node)
    graph.add_node("suggestion", suggestion_node)

    graph.set_entry_point("intent_detection")

    graph.add_edge("intent_detection", "suggestion")
    graph.add_edge("suggestion", END)

    return graph.compile()