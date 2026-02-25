# MTIT Lab 3 – Microservices Architecture

## Implemented Features

- Student Microservice (Port 8001)
- Course Microservice (Port 8002)
- API Gateway (Port 8000)
- JWT Authentication with /login endpoint
- Request Logging Middleware
- Enhanced Error Handling

## How to Run

### Install dependencies
pip install -r requirements.txt

### Run services (Open 3 terminals)

Student Service:
uvicorn main:app --reload --port 8001

Course Service:
uvicorn main:app --reload --port 8002

Gateway:
uvicorn main:app --reload --port 8000

## Swagger URLs

Gateway:
http://localhost:8000/docs

Student:
http://localhost:8001/docs

Course:
http://localhost:8002/docs