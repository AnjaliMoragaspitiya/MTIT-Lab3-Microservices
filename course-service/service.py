from data_service import (
    get_all_courses, get_course_by_id,
    add_course, update_course, delete_course
)
from models import CourseCreate, CourseUpdate

def list_courses():
    return get_all_courses()

def find_course(course_id: int):
    return get_course_by_id(course_id)

def create_course(course: CourseCreate):
    return add_course(course)

def edit_course(course_id: int, course_update: CourseUpdate):
    return update_course(course_id, course_update)

def remove_course(course_id: int):
    return delete_course(course_id)