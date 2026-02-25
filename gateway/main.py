from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Any, Optional

import httpx
import jwt
import time
from datetime import datetime, timedelta, timezone

app = FastAPI(title="API Gateway", version="1.0.0")

# Swagger JWT Security Scheme
security = HTTPBearer()

# Service URLs
SERVICES = {
    "student": "http://localhost:8001",
    "course": "http://localhost:8002"
}

# JWT Settings (Activity 2)
SECRET_KEY = "mysecret"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60  # 1 hour

# LOGIN MODELS (Activity 2)
class LoginRequest(BaseModel):
    username: str
    password: str

# Simple hardcoded users for lab demo
USERS = {
    "admin": "admin123",
    "user": "user123"
}

def create_access_token(data: dict, expires_minutes: int = TOKEN_EXPIRE_MINUTES) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token

@app.post("/login")
def login(payload: LoginRequest):
    """
    Simple login endpoint for LAB.
    If username/password correct -> return JWT token.
    """
    if payload.username not in USERS or USERS[payload.username] != payload.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"user": payload.username})
    return {"access_token": token, "token_type": "bearer"}

def verify_jwt_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Swagger sends: Authorization: Bearer <token>
    credentials.credentials contains only the token.
    """
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Logging Middleware (Activity 3)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    print(f"{request.method} {request.url.path} -> {response.status_code} ({duration_ms:.2f}ms)")
    return response

# Better Forwarding + Error Handling (Activity 4)
async def forward_request(method: str, service: str, path: str, json: Any = None) -> Any:
    if service not in SERVICES:
        return JSONResponse(status_code=500, content={
            "gateway_error": "Unknown service",
            "service": service
        })

    url = SERVICES[service] + path

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.request(method, url, json=json)

        # Pass through downstream errors with useful info
        if resp.status_code >= 400:
            content_type = resp.headers.get("content-type", "")
            details = resp.json() if content_type.startswith("application/json") else resp.text
            return JSONResponse(
                status_code=resp.status_code,
                content={
                    "gateway_error": "Downstream service error",
                    "service": service,
                    "path": path,
                    "details": details
                }
            )

        # Success response
        if resp.text:
            content_type = resp.headers.get("content-type", "")
            if content_type.startswith("application/json"):
                return resp.json()
            return {"message": resp.text}

        return None

    except httpx.ConnectError:
        return JSONResponse(status_code=503, content={
            "gateway_error": "Service unavailable",
            "service": service,
            "path": path,
            "details": f"Cannot connect to {url}. Is the service running?"
        })

    except httpx.RequestError as e:
        return JSONResponse(status_code=502, content={
            "gateway_error": "Bad gateway",
            "service": service,
            "path": path,
            "details": str(e)
        })

# Root (unprotected)
@app.get("/")
def read_root():
    return {
        "message": "API Gateway is running",
        "available_services": list(SERVICES.keys()),
        "login_endpoint": "/login"
    }

# Body Models (for Swagger)
class StudentCreate(BaseModel):
    name: str
    age: int
    email: str
    course: str

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    email: Optional[str] = None
    course: Optional[str] = None

class CourseCreate(BaseModel):
    name: str
    code: str
    description: str

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None

# Student Routes (Protected)
@app.get("/gateway/students")
async def get_all_students(user=Depends(verify_jwt_token)):
    return await forward_request("GET", "student", "/api/students")

@app.get("/gateway/students/{student_id}")
async def get_student(student_id: int, user=Depends(verify_jwt_token)):
    return await forward_request("GET", "student", f"/api/students/{student_id}")

@app.post("/gateway/students")
async def create_student(student: StudentCreate, user=Depends(verify_jwt_token)):
    return await forward_request("POST", "student", "/api/students", json=student.model_dump())

@app.put("/gateway/students/{student_id}")
async def update_student(student_id: int, student_update: StudentUpdate, user=Depends(verify_jwt_token)):
    return await forward_request("PUT", "student", f"/api/students/{student_id}",
                                 json=student_update.model_dump(exclude_none=True))

@app.delete("/gateway/students/{student_id}")
async def delete_student(student_id: int, user=Depends(verify_jwt_token)):
    return await forward_request("DELETE", "student", f"/api/students/{student_id}")

# Course Routes (Protected)
@app.get("/gateway/courses")
async def gateway_get_courses(user=Depends(verify_jwt_token)):
    return await forward_request("GET", "course", "/api/courses")

@app.get("/gateway/courses/{course_id}")
async def gateway_get_course(course_id: int, user=Depends(verify_jwt_token)):
    return await forward_request("GET", "course", f"/api/courses/{course_id}")

@app.post("/gateway/courses")
async def gateway_create_course(course: CourseCreate, user=Depends(verify_jwt_token)):
    return await forward_request("POST", "course", "/api/courses", json=course.model_dump())

@app.put("/gateway/courses/{course_id}")
async def gateway_update_course(course_id: int, course_update: CourseUpdate, user=Depends(verify_jwt_token)):
    return await forward_request("PUT", "course", f"/api/courses/{course_id}",
                                 json=course_update.model_dump(exclude_none=True))

@app.delete("/gateway/courses/{course_id}")
async def gateway_delete_course(course_id: int, user=Depends(verify_jwt_token)):
    return await forward_request("DELETE", "course", f"/api/courses/{course_id}")