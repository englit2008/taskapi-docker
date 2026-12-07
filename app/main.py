from fastapi import FastAPI
import os, psycopg2

app = FastAPI()

def db():
    return psycopg2.connect(os.environ["DATABASE_URL"])

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/tasks")
def tasks():
    with db() as c, c.cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS tasks(id serial, title text)")
        cur.execute("SELECT id, title FROM tasks")
        return [{"id": r[0], "title": r[1]} for r in cur.fetchall()]
