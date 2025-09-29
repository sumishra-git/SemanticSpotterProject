import os
import warnings
warnings.filterwarnings("ignore")
from langchain.prompts import PromptTemplate

os.environ.setdefault("CHROMA_TELEMETRY", "False")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

# Load OpenAI API key
with open("OPENAI_API_KEY.txt", "r") as f:
    OPENAI_API_KEY = f.read().strip()
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

EXCEL_FILE = "src/data/jira_defects.xlsx"
CHROMA_COLLECTION = "jira_defects"
CHROMA_PERSIST_DIR = "chromadb_persist"
CACHE_FILE = "query_cache.pkl"

TOP_K = 3

JIRA_BASE_URL = "https://susmitamishra.atlassian.net/jira/"
FLASK_SECRET_KEY = "some_random_secret_for_flask_sessions"

OPENAI_EMBED_MODEL = "text-embedding-ada-002"
LLM_MODEL_NAME = "gpt-3.5-turbo"

# Prompt template for Jira semantic summarization
JIRA_SUMMARY_PROMPT = PromptTemplate(
    input_variables=["user_query", "jiraID", "summary", "description", "component", "format_instructions"],
    template="""
You are a concise assistant. 

User query: "{user_query}"

Jira issue:
- JiraID: {jiraID}
- Summary: {summary}
- Description: {description}
- Component: {component}

Task: Provide a concise JSON object with the following keys:
- "jiraID": The Jira issue ID
- "component": The component of the Jira issue
- "summary": A brief summary of the Jira issue
- "suggested_action": Recommended action to resolve or address the issue
Return only the JSON. Ensure unique JiraIDs.
{format_instructions}
"""
)

