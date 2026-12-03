from fastapi import FastAPI
from routers import tasks, auth
from fastapi.responses import RedirectResponse


app = FastAPI(
    title="Task Manager API",
    version="1.0.0",
    description="REST API with JWT authentication, per-user tasks, PostgreSQL and Docker.",
)
app.include_router(tasks.router)
app.include_router(auth.router)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")
