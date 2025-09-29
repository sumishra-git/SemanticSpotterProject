import os
import pandas as pd
import warnings
warnings.filterwarnings("ignore")
import logging
from config import *
from cache import load_cache, save_cache

from langchain.schema import Document
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI

# ---------- Logging Setup ----------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Load query cache
query_cache = load_cache()

# -----------------------------
# Step 1: Read Excel into dicts
# -----------------------------

def read_excel_to_docs(excel_path):
    """
    Load Excel into row-level Documents using pandas.
    Each row → one Document (JiraID, Summary, Description).
    """
    df = pd.read_excel(excel_path).fillna("")
    logging.info(f"Loaded df: {df.head()}")
    
    docs = []
    for _, row in df.iterrows():
        content = f"{str(row['Summary']).strip()} - {str(row['Description']).strip()}"
        metadata = {
            "jiraID": str(row.get("JiraID", "")).strip(),
            "summary": str(row.get("Summary", "")).strip(),
            "component": str(row.get("Component", "")).strip()
        }
        docs.append(Document(page_content=content, metadata=metadata))

    logging.info(f"Loaded docs: {docs[:5]}")
    logging.info(f"Loaded {len(docs)} documents from Excel: {excel_path}")
    return docs

# -----------------------------
# Step 2: Embed and store in-memory
# -----------------------------
def embed_and_store():
    """
    Load or create Chroma vector store for Jira documents.
    If the collection already exists, simply load it.
    """
    # OpenAI embeddings
    embeddings_model = OpenAIEmbeddings(model=OPENAI_EMBED_MODEL, openai_api_key=OPENAI_API_KEY)

    # Load existing vector store if present
    if os.path.exists(CHROMA_PERSIST_DIR) and os.listdir(CHROMA_PERSIST_DIR):
        logging.info("Chroma collection already exists, loading vector store")
        return Chroma(collection_name=CHROMA_COLLECTION, persist_directory=CHROMA_PERSIST_DIR, embedding_function=embeddings_model)
    
    # Otherwise, read Excel and and create vector store
    docs = read_excel_to_docs(EXCEL_FILE)

    # Chroma vector store
    vectordb = Chroma(collection_name=CHROMA_COLLECTION, persist_directory=CHROMA_PERSIST_DIR, embedding_function=embeddings_model)
    # Add documents with metadata
    vectordb.add_texts(texts=[doc.page_content for doc in docs], metadatas=[doc.metadata for doc in docs])

    logging.info("Chroma vector store created and persisted")
    return vectordb

# -----------------------------
# Step 3: Query pipeline
# -----------------------------
def query_pipeline(vectordb, query, top_k=TOP_K):
    """
    Retrieve top_k nearest Jira issues for the user query.
    """
    if query in query_cache:
        logging.info(f"Query fetched from cache: '{query}'")
        return query_cache[query]

    logging.info(f"Query not in cache, performing similarity search: '{query}'")
    # Retrieve top_k documents 
    results = vectordb.similarity_search(query, k=top_k)
    #results = vectordb.max_marginal_relevance_search(query, k=top_k, fetch_k=top_k*2)
    logging.info(f"Fetched results: '{results}'")

    # Convert to list of dicts with relevant metadata
    output = [
        {
            "jiraID": doc.metadata.get("jiraID", ""),
            "summary": doc.metadata.get("summary", ""),
            "text": doc.page_content,
            "component": doc.metadata.get("component", "")
        }
        for doc in results
    ]

    # Save results in Pickle cache
    query_cache[query] = output
    save_cache(query_cache)

    logging.info(f"Fetched output: '{output}'")
    return output

# -----------------------------
# Step 4: Format answer with LLM
# -----------------------------
def format_answer(extracted, user_query):
    if not extracted:
        return "No matching Jira issue found."

    llm = ChatOpenAI(model_name=LLM_MODEL_NAME, temperature=0.0)
    
    # Structured output schema
    parser = StructuredOutputParser.from_response_schemas([
        ResponseSchema(name="jiraID", description="Jira issue ID"),
        ResponseSchema(name="component", description="Component of the Jira issue"),
        ResponseSchema(name="summary", description="Summary of the Jira issue"),
        ResponseSchema(name="suggested_action", description="Relevant description or key points")
    ])
    
    # Header
    answer_lines = []

    for top in extracted:
        # Fill the prompt template with format instructions
        prompt = JIRA_SUMMARY_PROMPT.format(
            user_query=user_query,
            jiraID=top['jiraID'],
            summary=top['summary'],
            description=top['text'][:700],
            component=top['component'],
            format_instructions=parser.get_format_instructions()
        )

        # Get LLM output
        response = llm.invoke(prompt)
        logging.info(f"Fetched llm response: '{response}'")
        result = parser.parse(response.content)
        logging.info(f"Parsed result: '{result}'")

        # Append in human-readable multi-line format
        answer_lines.append(
            f"JiraID: {result['jiraID']}<br>"
            f"Component: {result['component']}<br>"
            f"Summary: {result['summary']}<br>"
            f"Suggested action: {result['suggested_action']}<br>"
        )
    logging.info(f"Generated response: '{answer_lines}' for query: '{user_query}'")
    # Join lines for output
    return "<br>".join(answer_lines)

