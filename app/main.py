import uvicorn
from fastapi import FastAPI

from app.routers import auth, tasks

app = FastAPI()

app.include_router(auth.router)
app.include_router(tasks.router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
