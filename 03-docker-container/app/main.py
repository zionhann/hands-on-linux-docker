import os

from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Hello from FastAPI"}


@app.get("/hello")
def hello():
    return {"message": os.getenv("GREETING", "Hello")}
