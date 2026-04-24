from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
import os
from datetime import datetime
from database import get_db
from models import File, User
from utils.auth import get_current_active_user
from models.user import RoleEnum

router = APIRouter(prefix="/api/files", tags=["files"])

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    file_type: str = "leave_attachment",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    file_extension = os.path.splitext(file.filename)[1]
    filename = f"{datetime.utcnow().timestamp()}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    with open(filepath, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    db_file = File(
        filename=file.filename,
        filepath=filepath,
        file_type=file_type,
        uploader_id=current_user.id,
        department_id=current_user.department_id
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    
    return db_file

@router.get("/list")
async def get_files(
    skip: int = 0,
    limit: int = 100,
    filename: str = None,
    uploader: str = None,
    start_date: str = None,
    end_date: str = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(File)
    
    # 权限控制
    if current_user.role.name == RoleEnum.EMPLOYEE:
        query = query.filter(File.uploader_id == current_user.id)
    elif current_user.role.name == RoleEnum.MANAGER:
        query = query.filter(File.department_id == current_user.department_id)
    # HR 可以看到所有文件
    
    # 搜索条件
    if filename:
        query = query.filter(File.filename.contains(filename))
    if uploader:
        query = query.join(User).filter(User.name.contains(uploader))
    if start_date:
        query = query.filter(File.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        query = query.filter(File.created_at <= datetime.fromisoformat(end_date))
    
    files = query.offset(skip).limit(limit).all()
    return files

@router.get("/download/{file_id}")
async def download_file(
    file_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # 权限检查
    if current_user.role.name == RoleEnum.EMPLOYEE and file.uploader_id != current_user.id:
        raise HTTPException(status_code=403, detail="Permission denied")
    if current_user.role.name == RoleEnum.MANAGER and file.department_id != current_user.department_id:
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # 增加下载次数
    file.download_count += 1
    db.commit()
    
    if not os.path.exists(file.filepath):
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    return {"filepath": file.filepath, "filename": file.filename}

@router.delete("/delete/{file_id}")
async def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # 权限检查
    if current_user.role.name != RoleEnum.HR and file.uploader_id != current_user.id:
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # 删除文件
    if os.path.exists(file.filepath):
        os.remove(file.filepath)
    
    db.delete(file)
    db.commit()
    
    return {"message": "File deleted successfully"}
