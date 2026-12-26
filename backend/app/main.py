from fastapi import FastAPI

from app.api import auth, insights, records

app = FastAPI(
    title="ValencIA Tennis Performance AI",
    version="0.1.0",
    description="Personal tennis performance tracking API",
)

app.include_router(auth.router)
for router in records.routers:
    app.include_router(router)
app.include_router(insights.router)


@app.get("/")
def read_root():
    return {
        "message": "ValencIA Tennis Performance AI API is running"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}
