from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field, field_validator

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CoursesManager(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    duration: int = Field(gt=0)
    fee: int = Field(ge=0)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("name không được rỗng")
        return value


@app.get("/courses", tags=["Courses"], status_code=status.HTTP_200_OK)
def get_course(
    keyword: str | None = None,
    min_fee: int | None = None,
    max_fee: int | None = None
):
    result = courses

    if keyword:
        result = [
            c for c in result
            if keyword.lower() in c["name"].lower() or keyword.lower() in c["code"].lower()
        ]

    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]

    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return {
        "status": "success",
        "message": "Lấy danh sách khóa học thành công",
        "data": result
    }


@app.get("/courses/{course_id}", tags=["Courses"], status_code=status.HTTP_200_OK)
def get_course_detail(course_id: int):
    result_course = [c for c in courses if c["id"] == course_id]

    if not result_course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    return {
        "status": "success",
        "message": "Lấy khóa học thành công",
        "data": result_course[0]
    }


@app.post("/courses", tags=["Courses"], status_code=status.HTTP_201_CREATED)
def create_new_course(course: CoursesManager):
    exists_code = [c for c in courses if c["code"] == course.code]
    if exists_code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Code already exists")

    new_course = {
        "id": len(courses) + 1,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }

    courses.append(new_course)

    return {
        "status": "success",
        "message": "Tạo khóa học mới thành công",
        "data": new_course
    }


@app.put("/courses/{course_id}", tags=["Courses"], status_code=status.HTTP_200_OK)
def update_course(course_id: int, course: CoursesManager):
    exists_code = [c for c in courses if c["code"] == course.code and c["id"] != course_id]
    if exists_code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Code already exists")

    for c in courses:
        if c["id"] == course_id:
            c["code"] = course.code
            c["name"] = course.name
            c["duration"] = course.duration
            c["fee"] = course.fee

            return {
                "status": "success",
                "message": "Cập nhật khóa học thành công",
                "data": c
            }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")


@app.delete("/courses/{course_id}", tags=["Courses"], status_code=status.HTTP_200_OK)
def delete_course(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            courses.remove(c)

            return {
                "status": "success",
                "message": "Xóa khóa học thành công",
            }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")