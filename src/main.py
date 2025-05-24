
import redis
import os
import json
import uvicorn
import logging
import re
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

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

# Load setup.py to get app name and version
def get_setup_info():
    try:
        # Get the path to setup.py in the same directory as main.py
        setup_path = os.path.join(os.path.dirname(__file__), "setup.py")

        # Read the file as text
        with open(setup_path, 'r') as f:
            content = f.read()

        # Use regex to extract name and version
        name_match = re.search(r'name\s*=\s*["\']([^"\']+)["\']', content)
        version_match = re.search(r'version\s*=\s*["\']([^"\']+)["\']', content)

        name = name_match.group(1) if name_match else "unknown"
        version = version_match.group(1) if version_match else "0.0.0"

        return name, version
    except Exception as e:
        logger.error(f"Failed to read setup.py: {e}")
        return "unknown", "0.0.0"

APP_NAME, SETUP_VERSION = get_setup_info()
APP_VERSION = os.getenv("APP_VERSION", SETUP_VERSION)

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

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="A simple FastAPI application that integrates with Redis for lightweight data storage",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://localhost:3000",
    "https://talcrmapp.servehttp.com",
    # Add any other origins you need to support
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/whoami")
def whoami():
    return {"service": APP_NAME, "version": APP_VERSION}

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


@app.delete("/person/{id}")
def delete_person(id: str):
    if not check_redis():
        raise HTTPException(status_code=503, detail="Redis not available")

    key = f"person:{id}"

    # Check if the person exists
    if not r.exists(key):
        raise HTTPException(status_code=404, detail="Person not found")

    # Delete the person
    deleted = r.delete(key)

    if deleted:
        return {"id": id, "message": "Person deleted successfully"}
    else:
        raise HTTPException(status_code=500, detail="Failed to delete person")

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
