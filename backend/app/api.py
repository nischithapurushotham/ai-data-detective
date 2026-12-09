from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.about import build_about, is_about_question
from app.ask import question_to_sql
from app.history import find_cached, get_item, init_db, list_items, save_item
from app.query_runner import run_query

app = FastAPI(title="AI Data Detective")
init_db()


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.post("/ask")
def ask(body: Question):
    question = " ".join(body.question.split())
    if is_about_question(question):
        return build_about()
    result = find_cached(question)
    if result is None:
        try:
            sql = question_to_sql(question)
        except Exception:
            raise HTTPException(502, "The LLM request failed. Please try again.")
        result = {"sql": sql, **run_query(sql)}
    item_id = save_item(question, result)
    return {"id": item_id, "question": question, **result}


@app.get("/about")
def about():
    return build_about()


@app.get("/history")
def history():
    return list_items()


@app.get("/history/{item_id}")
def history_item(item_id: int):
    item = get_item(item_id)
    if item is None:
        raise HTTPException(404, "Not found")
    return item