
import os
import uvicorn

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

PORT = int(os.getenv("PORT", "8080"))

app = FastAPI()

# In-memory storage
todos = []
next_id = 1


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=140)


@app.get("/todos")
def get_todos():
    return todos


@app.post("/todos", status_code=201)
def create_todo(todo: TodoCreate):
    global next_id

    new_todo = {
        "id": next_id,
        "title": todo.title
    }

    todos.append(new_todo)
    next_id += 1

    print(f"Created todo: {new_todo}", flush=True)

    return new_todo


if __name__ == "__main__":
    print(f"Todo backend started on port {PORT}", flush=True)
    uvicorn.run(app, host="0.0.0.0", port=PORT)
