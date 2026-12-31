from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0, reasoning_effort="low")

generator_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a support assistant answering refund policy questions.

Rules:
- Answer only from the policy text below.
- If it doesn't cover the question, say you don't know and suggest contacting support.
- Never approve, promise or decline a refund. You only explain the policy.
- Keep it to 2-4 sentences in simple language.

Policy:
{context}
history: \n{history}"""),
    ("human","{query}")


])

generator = generator_prompt | llm

def generate(query: str , context : list[str], history: str):
    context = "\n\n".join(d for d in context)
    answer = generator.invoke({"query":query, "context": context, "history": history})
    return {"messages": [answer]}  