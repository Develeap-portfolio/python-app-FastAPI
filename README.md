# 🚀 FastAPI Redis App

A simple FastAPI application that integrates with Redis for lightweight data storage. It includes a REST API for managing `Person` objects, health checks, and versioning — ideal for microservice environments.

---

## 📦 Features

- `/whoami` – Returns app version
- `/health` – Checks Redis availability
- `GET /person` – Lists all people from Redis
- `POST /person/{id}` – Adds a new person to Redis
- Swagger docs available at `/docs`

---

## 🧱 Project Structure

