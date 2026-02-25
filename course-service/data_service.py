from models import Course, CourseCreate, CourseUpdate

courses_db = [
    Course(id=1, name="Microservices", code="MS101", description="Intro to Microservices"),
    Course(id=2, name="Cloud Computing", code="CC202", description="Cloud fundamentals"),
]

def get_all_courses():
    return courses_db

def get_course_by_id(course_id: int):
    return next((c for c in courses_db if c.id == course_id), None)

def add_course(course: CourseCreate):
    new_id = max(c.id for c in courses_db) + 1 if courses_db else 1
    new_course = Course(id=new_id, **course.model_dump())
    courses_db.append(new_course)
    return new_course

def update_course(course_id: int, course_update: CourseUpdate):
    course = get_course_by_id(course_id)
    if not course:
        return None
    updated_data = course.model_dump()
    for k, v in course_update.model_dump(exclude_unset=True).items():
        updated_data[k] = v
    updated_course = Course(**updated_data)
    index = courses_db.index(course)
    courses_db[index] = updated_course
    return updated_course

def delete_course(course_id: int):
    course = get_course_by_id(course_id)
    if not course:
        return False
    courses_db.remove(course)
    return True