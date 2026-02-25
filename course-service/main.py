from fastapi import FastAPI, HTTPException
from models import CourseCreate, CourseUpdate
from service import (
    list_courses,
    find_course,
    create_course,
    edit_course,
    remove_course
)

app = FastAPI(title="Course Microservice", version="1.0.0")

@app.get("/")
def root():
    return {
        "message": "Course Microservice is running",
        "available_endpoints": [
            "/api/courses",
            "/api/courses/{course_id}"
        ]
    }

# Get All Courses
@app.get("/api/courses")
def get_courses():
    return list_courses()

# Get Course By ID
@app.get("/api/courses/{course_id}")
def get_course(course_id: int):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

# Create New Course
@app.post("/api/courses")
def add_new_course(course: CourseCreate):
    return create_course(course)


# Update Course
@app.put("/api/courses/{course_id}")
def update_existing_course(course_id: int, course_update: CourseUpdate):
    updated = edit_course(course_id, course_update)
    if not updated:
        raise HTTPException(status_code=404, detail="Course not found")
    return updated

# Delete Course
@app.delete("/api/courses/{course_id}")
def delete_existing_course(course_id: int):
    ok = remove_course(course_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"message": "Course deleted successfully"}