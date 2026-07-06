from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from datetime import datetime, timezone

app = FastAPI()

courses_db = [
    {"id": 1, "course_name": "FastAPI Masterclass", "duration_hours": 32, "price": 1500000, "status": "active", "created_at": "2026-07-01T02:00:00Z"},
    {"id": 2, "course_name": "NextJS Next-Level", "duration_hours": 45, "price": 1800000, "status": "active", "created_at": "2026-07-01T03:15:00Z"}
]

class CourseCreate(BaseModel):
    course_name: str = Field(..., min_length=5)
    duration_hours: int = Field(..., gt=0)
    price: int = Field(..., ge=0)


def response_template(status_code, message, data, error, path):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "path": path
    }
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=response_template(
            exc.status_code,
            exc.detail["message"],
            None,
            exc.detail["error"],
            request.url.path
        )
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=response_template(
            422,
            "Dữ liệu gửi lên không hợp lệ!",
            None,
            exc.errors(),
            request.url.path
        )
    )


@app.get("/courses")
def get_courses():
    return response_template(
        200,
        "Lấy danh sách khóa học thành công!",
        courses_db,
        None,
        "/courses"
    )

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):

    for course in courses_db:
        if course["id"] == course_id:
            courses_db.remove(course)

            return response_template(
                200,
                "Xóa khóa học thành công!",
                None,
                None,
                f"/courses/{course_id}"
            )

    raise HTTPException(
        status_code=404,
        detail={
            "message": "Lỗi: Không tìm thấy mã khóa học yêu cầu để xóa!",
            "error": "ERR-EDU-02: Target course ID can not be found."
        }
    )