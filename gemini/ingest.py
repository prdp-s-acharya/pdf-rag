import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()

# 1. Load documents
loader = PyPDFLoader("../data/cv.pdf")
docs = loader.load()

# 2. Split text
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
splits = text_splitter.split_documents(docs)

# 3. Initialize embeddings
embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")

# 4. Save permanently to disk using persist_directory
print("Embedding and indexing documents...")
vectorstore = Chroma.from_documents(
    documents=splits, 
    embedding=embeddings,
    persist_directory="./chroma_db"  # This creates a local database folder
)
print("Ingestion complete! Database saved to ./chroma_db")
