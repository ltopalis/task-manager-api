from fastapi import FastAPI
from routers import tasks, auth
from fastapi.responses import RedirectResponse


app = FastAPI()
app.include_router(tasks.router)
app.include_router(auth.router)


@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")
