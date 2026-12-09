from fastapi import FastAPI

app = FastAPI(
    title="YouTube AI Studio API",
    description="Bilingual YouTube trend intelligence and video production API.",
    version="0.1.0",
)


@app.get("/", tags=["system"])
async def root() -> dict[str, str]:
    return {
        "name": "YouTube AI Studio API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
