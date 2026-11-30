from fastapi import FastAPI
from database import Base, engine
from routers import tasks
import models


Base.metadata.create_all(engine)

app = FastAPI()
app.include_router(tasks.router)


@app.get("/health")
def health():
    return {"status": "ok"}
