"""Exercise FastAPI & REST:
Create a FastAPI backend that helps you to remember all the people that you have met at IT Sonix.

A person has a first name, a last name, a position of IT Sonix, a birth date and a comment (first name and last name are required, the other fields are optional)
The data should be persisted by the backend in a Postgres database (the Postgres should be added via Docker)

There should be API endpoints for:
Adding a new person
Update an existing person
Loading all persons

Once successfully implemented, test the backend by adding and updating some people and of course showing the people. Use curl or some other tool for making REST calls to test it.

"""

# 5 attributes of a person: first name, last name, position, birth date and comment
# endpoints for adding, updating and loading persons
# Domain - path endpoint- query parameter 

from fastapi import FastAPI
from pydantic import BaseModel

from pydantic_model import UserCreate, UserUpdate 
from datetime import date
import psycopg2
import os
import uvicorn

app = FastAPI(  title="Backend to remember people met at IT Sonix",
    description="API for managing people met at IT Sonix",
    version="1.0.0",)

def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        database=os.getenv("POSTGRES_DB", "mydatabase"),
        user=os.getenv("POSTGRES_USER", "myuser"),
        password=os.getenv("POSTGRES_PASSWORD", "mypassword"),
    )

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/person/{person_id}")
def read_item(person_id: int, q: str | None = None):
    return {"person_id": person_id, "q": q}

@app.post("/persons")
def create_user(user: UserCreate):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO users (first_name, last_name, position, birthdate, comment)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id, first_name, last_name, position, birthdate, comment;
        """,
        (user.first_name, user.last_name, user.position, user.birth_date, user.comment)
    )

    new_user = cur.fetchone()
    conn.commit()

    cur.close()
    conn.close()

    return {
        "id": new_user[0],
        "first_name": new_user[1],
        "last_name": new_user[2],
        "position": new_user[3],
        "birthdate": str(new_user[4]) if new_user[4] is not None else None,
        "comment": new_user[5],
    }

@app.get("/load_persons")
def load_persons():
    """Load and return all users that are already registered in the DB."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, first_name, last_name, position, birthdate, comment
        FROM users
        ORDER BY id;
        """
    )

    rows = cur.fetchall() 
    cur.close()
    conn.close()

    persons = []
    for r in rows:
        persons.append({
            "id": r[0],
            "first_name": r[1],
            "last_name": r[2],
            "position": r[3],
            "birthdate": str(r[4]) if r[4] is not None else None,
            "comment": r[5],
        })

    return {"persons": persons}

@app.post("/persons/{person_id}")
def update_person(person_id: int, user: UserUpdate):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE users
        SET first_name = %s, last_name = %s, position = %s, birthdate = %s, comment = %s
        WHERE id = %s
        RETURNING id, first_name, last_name, position, birthdate, comment;
        """,
        (user.first_name, user.last_name, user.position, user.birth_date, user.comment)
    )

    new_user = cur.fetchone()
    conn.commit()

    cur.close()
    conn.close()

    return {
        "id": new_user[0],
        "first_name": new_user[1],
        "last_name": new_user[2],
        "position": new_user[3],
        "birthdate": str(new_user[4]) if new_user[4] is not None else None,
        "comment": new_user[5],
    }   




if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)




