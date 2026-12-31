import os
import logging
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Configure basic logging so errors show up in the console
logging.basicConfig(level=logging.INFO)
load_dotenv()

embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    output_dimensionality=1536,
    api_key=os.getenv("GOOGLE_API_KEY")
)

def get_retriever():
    index_path = "policy_index"
    
    if not os.path.exists(index_path):
        logging.error(f"Index directory '{index_path}' not found.")
        return None

    try:
        vectorstore = FAISS.load_local(
            index_path,
            embedding_model,
            allow_dangerous_deserialization=True,
        )
        return vectorstore.as_retriever(search_kwargs={"k": 3})
        
    except Exception as e:
        logging.error(f"Failed to load FAISS index: {e}")
        return None
