from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis
import os
import json
import uvicorn
import logging

app = FastAPI()

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("redis-app")

# Redis client setup
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_USERNAME = os.getenv("REDIS_USERNAME", None)
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)

logger.info(f"Connecting to Redis at {REDIS_HOST}:{REDIS_PORT} with username '{REDIS_USERNAME}'")

r = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    username=REDIS_USERNAME,
    password=REDIS_PASSWORD,
    decode_responses=True
)

# App version
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

# Port to run the app
APP_PORT = int(os.getenv("APP_PORT", 3000))

# Person model
class Person(BaseModel):
    name: str
    age: int
    email: str

def check_redis():
    try:
        r.ping()
        return True
    except redis.exceptions.ConnectionError as e:
        logger.error(f"Redis connection error: {e}")
        return False

@app.get("/whoami")
def whoami():
    return {"version": APP_VERSION}

@app.get("/health")
def health():
    if check_redis():
        return {"status": "ok"}
    raise HTTPException(status_code=503, detail="Redis not available")

@app.get("/person")
def get_all_people():
    if not check_redis():
        raise HTTPException(status_code=503, detail="Redis not available")
    keys = r.keys("person:*")
    people = [json.loads(r.get(key)) | {"id": key.split(":")[1]} for key in keys]
    return people

@app.post("/person/{id}")
def add_person(id: str, person: Person):
    if not check_redis():
        raise HTTPException(status_code=503, detail="Redis not available")
    key = f"person:{id}"
    if r.exists(key):
        raise HTTPException(status_code=409, detail="Person already exists")
    r.set(key, person.json())
    return {"id": id, "message": "Person added"}

# Run with uvicorn if executed directly
if __name__ == "__main__":
    print("Swagger UI available at http://localhost:{}/docs".format(APP_PORT))
    uvicorn.run("main:app", host="0.0.0.0", port=APP_PORT, reload=True)