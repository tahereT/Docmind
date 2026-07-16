from fastapi import FastAPI

app = FastAPI(title="DocMind API")


@app.get("/health")
def health():
    return {"status": "ok"}