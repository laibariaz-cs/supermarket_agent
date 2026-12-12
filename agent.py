
import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain.tools import tool

from langchain_core.messages import HumanMessage
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_mcp_adapters.client import MultiServerMCPClient


# Load environment variables from .env file
load_dotenv()


# --------------------------------
# PROJECT PATHS
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent

POLICY_FILE = BASE_DIR / "data" / "store_policy.txt"

STOCK_SERVER_FILE = BASE_DIR / "stock_server.py"


# --------------------------------
# MODEL SETTINGS
# --------------------------------

# Gemini model for chat
CHAT_MODEL = "gemini-3.5-flash-lite"
CHAT_PROVIDER = "google_genai"

# Ollama model for embeddings
EMBED_MODEL = "ollama:nomic-embed-text"


# --------------------------------
# INITIALIZE MODELS
# --------------------------------

print("Loading Gemini model...")

chat_model = init_chat_model(
    CHAT_MODEL,
    model_provider=CHAT_PROVIDER
)

print("Loading Ollama embedding model...")

embedding_model = init_embeddings(
    EMBED_MODEL
)


# --------------------------------
# LOAD POLICY DATA
# --------------------------------

if not POLICY_FILE.exists():
    raise FileNotFoundError(
        f"Policy file not found: {POLICY_FILE}"
    )

policy_text = POLICY_FILE.read_text(
    encoding="utf-8"
)


# Split policy into smaller chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)

chunks = text_splitter.split_text(policy_text)

documents = [
    Document(page_content=chunk)
    for chunk in chunks
]


# --------------------------------
# CREATE VECTOR STORE
# --------------------------------

print("Creating policy vector store...")

vector_store = InMemoryVectorStore(
    embedding=embedding_model
)

vector_store.add_documents(documents)

print("Policy data loaded successfully!")


# --------------------------------
# POLICY SEARCH TOOL
# --------------------------------

@tool
def search_policy(question: str) -> str:
    """Search the supermarket policy document."""

    results = vector_store.similarity_search(
        question,
        k=3
    )

    if not results:
        return "No relevant policy information was found."

    return "\n\n".join(
        document.page_content
        for document in results
    )


# --------------------------------
# SYSTEM PROMPT
# --------------------------------

SYSTEM_PROMPT = """
You are a helpful supermarket assistant.

Follow these instructions:

1. For store policy questions, use search_policy.
2. For product stock questions, use check_stock.
3. Do not make up information.
4. Give simple and clear answers.
5. If information is not available, say so clearly.
"""


# --------------------------------
# ASK QUESTION FUNCTION
# --------------------------------

async def ask_question(agent, question):

    response = await agent.ainvoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        }
    )

    messages = response["messages"]

    # Find the final AI response
    for message in reversed(messages):

        if message.type == "ai" and message.content:

            print("\nAssistant:")
            print(message.content)

            return

    print("No response received.")


# --------------------------------
# MAIN FUNCTION
# --------------------------------

async def main():

    # Check whether stock server file exists
    if not STOCK_SERVER_FILE.exists():
        raise FileNotFoundError(
            f"Stock server file not found: {STOCK_SERVER_FILE}"
        )

    print("\nConnecting to stock MCP server...")

    # Use the same Python environment as this project
    client = MultiServerMCPClient(
        {
            "stock": {
                "command": sys.executable,
                "args": [
                    str(STOCK_SERVER_FILE)
                ],
                "transport": "stdio"
            }
        }
    )

    # Load MCP tools
    mcp_tools = await client.get_tools()

    print("Stock MCP server connected!")
    print("Available stock tools:", [tool.name for tool in mcp_tools])

    # Combine policy and stock tools
    all_tools = [search_policy] + mcp_tools

    # Create AI agent
    agent = create_agent(
        model=chat_model,
        tools=all_tools,
        system_prompt=SYSTEM_PROMPT
    )

    print("\nSupermarket Assistant is ready!")

    # Ask questions continuously
    while True:

        question = input(
            "\nAsk a question (or type 'exit' to stop): "
        )

        if question.lower().strip() == "exit":

            print("Assistant stopped.")
            break

        if not question.strip():
            continue

        try:

            await ask_question(
                agent,
                question
            )

        except Exception as error:

            print("\nSomething went wrong:")
            print(error)


# --------------------------------
# RUN PROGRAM
# --------------------------------

if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nAssistant stopped.")

    except Exception as error:
        print("\nProgram error:")
        print(error)
