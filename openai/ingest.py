import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

# 1. Set your OpenAI API Key
load_dotenv()

# 2. Point to your local document
pdf_path = "cv.pdf"

if not os.path.exists(pdf_path):
    raise FileNotFoundError(f"Could not find '{pdf_path}' in your current directory. Please drop your file here.")

print(f"Loading {pdf_path}...")
loader = PyPDFLoader(pdf_path)
docs = loader.load()

# 3. Split the document into chunks optimized for LLM context windows
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, 
    chunk_overlap=200
)
splits = text_splitter.split_documents(docs)
print(f"Split document into {len(splits)} distinct text chunks.")

# 4. Initialize OpenAI Embeddings (Outputs 1536-dimension vectors)
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# 5. Build and persist the vector database locally
persist_directory = "./chroma_db_openai"
print(f"Computing embeddings and saving vector index to {persist_directory}...")

vectorstore = Chroma.from_documents(
    documents=splits, 
    embedding=embeddings,
    persist_directory=persist_directory
)

print("✅ Ingestion complete! Your local OpenAI vector database is ready to use.")
