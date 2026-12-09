from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.ask import question_to_sql
from app.query_runner import run_query

app = FastAPI(title="AI Data Detective")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.post("/ask")
def ask(body: Question):
    try:
        sql = question_to_sql(body.question)
    except Exception:
        raise HTTPException(502, "The LLM request failed. Please try again.")
    return {"sql": sql, **run_query(sql)}