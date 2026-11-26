from fastapi import FastAPI
import uvicorn

from .routers import auth

app = FastAPI()

app.include_router(auth.router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)