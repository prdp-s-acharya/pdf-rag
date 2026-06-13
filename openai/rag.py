import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

# 1. Load keys securely from your local .env file
load_dotenv()

if not os.environ.get("OPENAI_API_KEY"):
    raise ValueError("CRITICAL: OPENAI_API_KEY is missing from your .env file!")

# 2. Configuration & Vector Database Initialization
persist_directory = "./chroma_db_openai"
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

if not os.path.exists(persist_directory):
    raise FileNotFoundError(
        f"Database directory '{persist_directory}' not found. "
        "Please execute your ingestion script (ingest_openai.py) first to index your documents."
    )

vectorstore = Chroma(
    persist_directory=persist_directory, 
    embedding_function=embeddings
)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# 3. Initialize OpenAI Chat Model (Using cost-efficient, high-speed gpt-4o-mini)
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

# 4. Define the Prompt Layout
system_prompt = (
    "You are an assistant for question-answering tasks.\n"
    "Use the following pieces of retrieved context to answer the question.\n"
    "If you don't know the answer, say that you don't know.\n\n"
    "Context:\n{context}"
)
prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}"),
])

# Helper function to join raw document chunks into a clean text block
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# 5. Assemble the Standard LCEL RAG Chain
rag_chain = (
    {"context": retriever | format_docs, "input": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

# 6. Interactive Terminal Runtime Loop
print("\n🚀 OpenAI Standard RAG Pipeline Online! (Type 'exit' to quit)")
print("-" * 60)

while True:
    try:
        user_query = input("\nAsk a question about your documents: ").strip()
        if not user_query:
            continue
        if user_query.lower() == 'exit':
            print("Shutting down pipeline. Goodbye!")
            break
        
        # Execute query straight through the chain layout
        response = rag_chain.invoke(user_query)
        print(f"\nAnswer:\n{response}")
        
    except KeyboardInterrupt:
        print("\nExiting...")
        break
    except Exception as e:
        print(f"\nAn error occurred: {e}")
