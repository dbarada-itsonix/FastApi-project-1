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
import os
import uvicorn
from models import SessionLocal, User as ORMUser, Base, engine

app = FastAPI(  title="Backend to remember people met at IT Sonix",
    description="API for managing people met at IT Sonix",
    version="1.0.0",)

@app.on_event("startup")
def on_startup():
    # create tables if they don't exist (safe when using existing init.sql)
    Base.metadata.create_all(bind=engine)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/person/{person_id}")
def read_item(person_id: int, q: str | None = None):
    return {"person_id": person_id, "q": q}

@app.post("/persons")
def create_user(user: UserCreate):
    with SessionLocal() as db:
        new_user = ORMUser(
            first_name=user.first_name,
            last_name=user.last_name,
            position=user.position,
            birthdate=user.birth_date,
            comment=user.comment,
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "id": new_user.id,
            "first_name": new_user.first_name,
            "last_name": new_user.last_name,
            "position": new_user.position,
            "birthdate": str(new_user.birthdate) if new_user.birthdate is not None else None,
            "comment": new_user.comment,
        }

@app.get("/load_persons")
def load_persons():
    """Load and return all users that are already registered in the DB."""
    with SessionLocal() as db:
        rows = db.query(ORMUser).order_by(ORMUser.id).all()

        persons = []
        for r in rows:
            persons.append({
                "id": r.id,
                "first_name": r.first_name,
                "last_name": r.last_name,
                "position": r.position,
                "birthdate": str(r.birthdate) if r.birthdate is not None else None,
                "comment": r.comment,
            })

        return {"persons": persons}

@app.post("/persons/{person_id}")
def update_person(person_id: int, user: UserUpdate):
    with SessionLocal() as db:
        obj = db.get(ORMUser, person_id)
        if obj is None:
            return {"error": "person not found"}

        # update only provided fields
        if user.first_name is not None:
            obj.first_name = user.first_name
        if user.last_name is not None:
            obj.last_name = user.last_name
        if user.position is not None:
            obj.position = user.position
        if user.birth_date is not None:
            obj.birthdate = user.birth_date
        if user.comment is not None:
            obj.comment = user.comment

        db.add(obj)
        db.commit()
        db.refresh(obj)

        return {
            "id": obj.id,
            "first_name": obj.first_name,
            "last_name": obj.last_name,
            "position": obj.position,
            "birthdate": str(obj.birthdate) if obj.birthdate is not None else None,
            "comment": obj.comment,
        }




if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)




