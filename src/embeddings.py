from langchain_text_splitters import MarkdownHeaderTextSplitter 
from langchain_community.vectorstores import FAISS 
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os 
from dotenv import load_dotenv

load_dotenv() 

embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    output_dimensionality=1536,
    api_key=os.getenv("GOOGLE_API_KEY")
)


with open("data/refund_policy.md", encoding='utf-8') as f:
    text = f.read() 

splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#","title"), ("##","section")],
    strip_headers=False,
)

docs = splitter.split_text(text)
for d in docs:
    print(d.metadata.get("section"), "->", len(d.page_content))

if os.path.exists("policy_index"):
    vectorstore = FAISS.load_local(
        "policy_index",
        embedding_model,
        allow_dangerous_deserialization=True,  # the index uses pickle
    )
    print("loaded local")
else:
    vectorstore = FAISS.from_documents(docs, embedding_model)
    vectorstore.save_local("policy_index")

retriever = vectorstore.as_retriever(search_kwargs={'k':3})

result = retriever.invoke("how to request a refund")
print(result)