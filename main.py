from pathlib import Path
import uuid

from fastapi import FastAPI, File, Form, UploadFile, HTTPException


app = FastAPI()


# Thư mục lưu tài liệu
UPLOAD_DIR = Path("storage/documents")

# Tự động tạo thư mục nếu chưa tồn tại
UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Các loại tài liệu được phép
ALLOWED_DOCUMENT_TYPES = {
    "lecture",
    "assignment",
    "reference",
}


# Các phần mở rộng file được phép
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
}


# Kích thước file tối đa: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024


@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):

    title = title.strip()

    if title == "":
        raise HTTPException(
            status_code=400,
            detail="Document title is required"
        )

    course_code = course_code.strip().upper()

    if course_code == "":
        raise HTTPException(
            status_code=400,
            detail="Course code is required"
        )


    document_type = document_type.strip().lower()

    if document_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Document type must be one of: "
                "lecture, assignment, reference"
            )
        )


    original_filename = document.filename or ""

    if original_filename.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="File is required"
        )

    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="File type is not allowed"
        )


    content = await document.read()

    if len(content) == 0:
        raise HTTPException(
            status_code=400,
            detail="File cannot be empty"
        )


    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File must not exceed 10 MB"
        )


    # Không sử dụng trực tiếp tên file người dùng gửi.
    #
    # Ví dụ:
    # baitap.pdf
    #
    # sẽ được lưu thành:
    # 550e8400-e29b-41d4-a716-446655440000.pdf

    new_filename = f"{uuid.uuid4()}{extension}"

    file_path = UPLOAD_DIR / new_filename

    with open(file_path, "wb") as output_file:
        output_file.write(content)


    return {
        "success": True,
        "message": "Document uploaded successfully",
        "data": {
            "title": title,
            "course_code": course_code,
            "document_type": document_type,
            "description": description,
            "original_filename": original_filename,
            "stored_filename": new_filename,
            "file_path": str(file_path),
            "file_size": len(content),
        },
    }


@app.get("/")
def home():
    return {
        "message": "Document Upload API is running"
    }