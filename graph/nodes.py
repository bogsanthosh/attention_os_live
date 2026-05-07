from langchain_ollama import ChatOllama
from memory.event_store import build_context_summary

llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0,
    num_ctx=2048,
    num_predict=400
)


def intent_detection_node(state):
    context = build_context_summary()

    prompt = f"""
You are AttentionOS, an intent detection agent.

Analyze the user's real screen activity.

Your job:
1. Infer what the user is trying to do
2. Detect if the user seems stuck, debugging, learning, comparing, writing, configuring, searching, designing, coding, operating a system, or troubleshooting
3. Return a short intent label
4. Return confidence from 0 to 1
5. Explain the reason briefly

Recent screen context:
{context}

Return in this exact format:

Intent: <short label>
Confidence: <0.00 to 1.00>
Reason: <brief reason>
"""

    response = llm.invoke(prompt)
    output = response.content.strip()

    intent = "unknown"
    confidence = 0.65

    for line in output.splitlines():
        if line.lower().startswith("intent:"):
            intent = line.split(":", 1)[1].strip()
        if line.lower().startswith("confidence:"):
            try:
                confidence = float(line.split(":", 1)[1].strip())
            except:
                confidence = 0.65

    state["intent"] = intent
    state["confidence_score"] = confidence
    state["detected_patterns"] = [{"llm_analysis": output}]

    state["trace"].append({
        "node": "universal_intent_detection_agent",
        "status": "success",
        "raw_output": output
    })

    return state


def suggestion_node(state):
    context = build_context_summary()

    prompt = f"""
You are AttentionOS, a proactive AI assistant.

The system is observing the user's actual screen activity locally.

Detected intent:
{state["intent"]}

Recent screen context:
{context}

Give a helpful proactive suggestion.

Rules:
- Do not mention private/sensitive content.
- Do not suggest destructive commands.
- If unsure, ask a safe clarifying question.
- Give practical next steps.
- Keep it concise.

Output:
1. What the user appears to be doing
2. Where they may be stuck
3. Suggested next 3 actions
"""

    response = llm.invoke(prompt)

    state["suggestion"] = response.content.strip()

    state["trace"].append({
        "node": "universal_suggestion_agent",
        "status": "success"
    })

    return state