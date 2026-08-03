import sqlite3

conn = sqlite3.connect("company.db")
cursor = conn.cursor()

# Create table
# Drop any existing table to apply the new schema with separate first_name and
# last_name columns.
cursor.execute("DROP TABLE IF EXISTS employees")
cursor.execute("""
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    department TEXT,
    salary INTEGER,
    experience INTEGER
)
""")

# Insert sample data
# Split full names into first and last names for the new schema.
employees = [
    (1, "Sai", "", "DevOps", 1800000, 10),
    (2, "Anita", "", "Data Science", 1500000, 7),
    (3, "Rahul", "", "Backend", 1200000, 5),
    (4, "Meena", "", "DevOps", 1400000, 6),
    (5, "Kiran", "", "Data Science", 2000000, 12),
]

# Insert using explicit column list to match the new schema.
cursor.executemany(
    "INSERT OR REPLACE INTO employees (id, first_name, last_name, department, salary, experience) VALUES (?, ?, ?, ?, ?, ?)",
    employees,
)

conn.commit()
conn.close()

print("✅ SQLite DB created with sample data")


from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent

# Local vLLM endpoint (OpenAI-compatible /v1)
VLLM_BASE_URL = "http://192.168.51.100:8000/v1"
VLLM_API_KEY = "not-needed"          # vLLM ignores this unless launched with --api-key
MODEL = "openai/gpt-oss-120b"

# LLM
llm = ChatOpenAI(
    model=MODEL,
    temperature=0,
    base_url=VLLM_BASE_URL,
    api_key=VLLM_API_KEY,
)

# Connect to SQLite
db = SQLDatabase.from_uri("sqlite:///company.db")

# Create SQL Agent
# The SQL agent sometimes fails to parse the LLM's raw output, especially when using
# non‑OpenAI endpoints like vLLM. Enabling `handle_parsing_errors` allows the agent to
# gracefully recover and retry instead of raising an exception.
# The SQL agent sometimes fails to parse the LLM's raw output, especially when using
# non‑OpenAI endpoints like vLLM. We can instruct the underlying AgentExecutor to
# handle parsing errors by passing `handle_parsing_errors=True` via `agent_executor_kwargs`.
agent = create_sql_agent(
    llm=llm,
    db=db,
    verbose=True,
    agent_type="tool-calling",
    agent_executor_kwargs={"handle_parsing_errors": True},
)

# Ask Natural Language Question
question = "Who are the employees working in DevOps and what are their salaries?"
response = agent.invoke({"input": question})
print("\n🟢 Final Answer:\n", response["output"])

# Ask Natural Language Question
question = "Who has the highest salary?"
response = agent.invoke({"input": question})
print("\n🟢 Final Answer:\n", response["output"])

# Ask Natural Language Question
question = "Show employees with more than 8 years of experience?"
response = agent.invoke({"input": question})
print("\n🟢 Final Answer:\n", response["output"])