import sqlite3
from datetime import date
from typing import TypedDict, Annotated, Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

from src.retrievel import get_retriever
from src.generate import generate

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0, reasoning_effort="low")
retriever = get_retriever()          # load once, not on every message

DB_PATH = "database.db"
REFUND_WINDOW_DAYS = 7
AUTO_LIMIT = 1000

class State(TypedDict):
    messages: Annotated[list, add_messages]
    query: str
    context: list[str]
    user_id: str
    intent: str
    order: dict | None
    decision: str
    reason: str

def history_text(messages):
    return "\n".join(f"{m.type}: {m.content}" for m in messages) or "none"

# ---------- router ----------
class Route(BaseModel):
    intent: Literal["chat", "policy", "refund"] = Field(
        description="Where to send the latest user message")

ROUTER_PROMPT = """Classify the user's latest message.
refund: they want money back for their own order, or are following up on that request.
policy: they ask about rules, such as the refund window, timelines or eligible items.
chat: greetings, small talk and anything else.

"Can I get a refund after 10 days?" is policy.
"I want a refund for my headphones" is refund.

Chat history:
{history}"""

router_prompt = ChatPromptTemplate.from_messages(
    [("system", ROUTER_PROMPT), ("human", "{question}")])
router_llm = llm.with_structured_output(Route, method="json_schema")

def router(state: State):
    history = history_text(state.get("messages", [])[-6:])
    result = router_llm.invoke(
        router_prompt.invoke({"question": state["query"], "history": history}))
    return {"intent": result.intent, "order": None, "decision": "", "reason": "",
            "messages": [("user", state["query"])]}

# ---------- chat and policy ----------
CHAT_PROMPT = """You are a friendly shop support assistant. Keep replies short.
Never promise or confirm a refund, and don't state policy rules."""

def chat(state: State):
    return {"messages": [llm.invoke([("system", CHAT_PROMPT), *state["messages"][-6:]])]}

def retrieval_node(state: State):
    docs = retriever.invoke(state["query"])
    return {"context": [d.page_content for d in docs]}

def generator_node(state: State):
    history = history_text(state["messages"][-3:])
    result = generate(state["query"], state["context"], history)
    return {"messages": [result["messages"][-1]]}  # the AIMessage itself

# ---------- refund ----------
def verify_purchase(state: State):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM orders WHERE id = ?",
                       (state["user_id"],)).fetchone()
    conn.close()
    if row is None:
        return {"order": None, "decision": "decline", "reason": "No order found on your account"}
    order = dict(row)
    delivered = date.fromisoformat(order["delivered_on"])
    order["days_since_delivery"] = (date.today() - delivered).days
    return {"order": order, "decision": ""}

def assess(state: State):
    o = state["order"]
    if o["status"] != "paid":
        return {"decision": "decline", "reason": "This order was not paid"}
    if o["refunded"]:
        return {"decision": "decline", "reason": "This order is already refunded"}
    if o["days_since_delivery"] > REFUND_WINDOW_DAYS:
        return {"decision": "decline", "reason": "The 7-day refund window has closed"}
    if o["amount"] > AUTO_LIMIT:
        return {"decision": "human", "reason": "Amount is above the auto-refund limit"}
    if o["partial_refund"] or o["disputed"]:
        return {"decision": "human", "reason": "Order has a partial refund or dispute"}
    return {"decision": "auto", "reason": ""}

def human_review(state: State):
    verdict = interrupt({"user": state["user_id"], "order": state["order"],
                         "why": state["reason"]})
    if verdict["approved"]:
        return {"decision": "auto"}
    return {"decision": "decline", "reason": "Our team reviewed it and did not approve it"}

def mark_refunded(user_id: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    with conn:
        cur = conn.execute(
            "UPDATE orders SET refunded = 1, refunded_on = ? WHERE id = ? AND refunded = 0",
            (date.today().isoformat(), user_id))
    conn.close()
    return cur.rowcount == 1

def execute_refund(state: State):
    if not mark_refunded(state["user_id"]):
        return {"reason": "This order is already refunded."}
    o = state["order"]
    return {"reason": f"Your refund of ₹{o['amount']:.0f} for {o['item']} is approved."}

def decline(state: State):
    return {"reason": f"Sorry, we can't refund this. {state['reason']}."}

def reply(state: State):
    return {"messages": [("assistant", state["reason"])]}

# ---------- graph ----------
builder = StateGraph(State)
for node in [router, chat, retrieval_node, generator_node, verify_purchase,
             assess, human_review, execute_refund, decline, reply]:
    builder.add_node(node.__name__, node)

builder.add_edge(START, "router")
builder.add_conditional_edges("router", lambda s: s["intent"],
    {"chat": "chat", "policy": "retrieval_node", "refund": "verify_purchase"})
builder.add_edge("chat", END)
builder.add_edge("retrieval_node", "generator_node")
builder.add_edge("generator_node", END)
builder.add_conditional_edges("verify_purchase",
    lambda s: "decline" if s["decision"] == "decline" else "assess", ["decline", "assess"])
builder.add_conditional_edges("assess", lambda s: s["decision"],
    {"auto": "execute_refund", "human": "human_review", "decline": "decline"})
builder.add_conditional_edges("human_review", lambda s: s["decision"],
    {"auto": "execute_refund", "decline": "decline"})
builder.add_edge("execute_refund", "reply")
builder.add_edge("decline", "reply")
builder.add_edge("reply", END)

graph = builder.compile(checkpointer=InMemorySaver())

#graph.get_graph().print_ascii()
if __name__ == "__main__":
    config = {"configurable": {"thread_id": "user-1"}}
    result = graph.invoke(
        {"user_id": "Suraj", "query": "ok thank you"}, config=config
    )
    print(result["messages"][-1].content)
