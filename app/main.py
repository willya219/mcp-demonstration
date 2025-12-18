from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import sqlite3
import os
from datetime import datetime

app = FastAPI()

# Configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "todos.db")
templates = Jinja2Templates(directory="app/templates")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    conn = get_db_connection()
    todos = conn.execute("SELECT * FROM todos ORDER BY created_at DESC").fetchall()
    conn.close()
    return templates.TemplateResponse(
        "index.html", {"request": request, "todos": todos}
    )


@app.post("/add")
async def add_todo(task: str = Form(...), due_date: str = Form(...)):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO todos (task, status, created_at, due_date) VALUES (?, ?, ?, ?)",
        (task, "pending", datetime.now().isoformat(), due_date),
    )
    conn.commit()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


@app.post("/complete/{todo_id}")
async def complete_todo(todo_id: int):
    conn = get_db_connection()
    conn.execute('UPDATE todos SET status = "completed" WHERE id = ?', (todo_id,))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


@app.post("/delete/{todo_id}")
async def delete_todo(todo_id: int):
    conn = get_db_connection()
    conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
