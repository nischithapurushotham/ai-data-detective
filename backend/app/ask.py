from dotenv import load_dotenv
from google import genai

from app.database import connect
from app.query_runner import run_query

load_dotenv()


def get_schema():
    connection = connect()
    try:
        rows = connection.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
        return "\n".join(row[0] for row in rows)
    finally:
        connection.close()


def question_to_sql(question):
    prompt = f"""Write one SQLite SELECT query that answers the question.
Return only the SQL, with no explanation or markdown.
For rankings or totals, include the numbers used, with clear column names.
Round money to 2 decimal places.

Schema:
{get_schema()}

Question: {question}"""
    print("Asking Gemini...", flush=True)
    client = genai.Client(http_options={"timeout": 120000})
    reply = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
        store=False,
        generation_config={"thinking_level": "low"},
    )
    text = reply.output_text.strip()
    return text.removeprefix("```sql").removeprefix("```").removesuffix("```").strip()


if __name__ == "__main__":
    question = input("Your question: ")
    try:
        sql = question_to_sql(question)
    except Exception as error:
        print("LLM request failed:", error)
    else:
        print("\nSQL:\n" + sql)
        print("\nResult:", run_query(sql))