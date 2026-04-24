import sys
import os

# 添加当前目录到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入必要的模块
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum, Text, Boolean
from sqlalchemy.orm import relationship
import enum

# 数据库配置
SQLALCHEMY_DATABASE_URL = "sqlite:///./oa.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# 依赖项，用于获取数据库会话
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 角色枚举
class RoleEnum(str, enum.Enum):
    EMPLOYEE = 'employee'
    MANAGER = 'manager'
    HR = 'hr'

# 文件类型枚举
class FileTypeEnum(str, enum.Enum):
    LEAVE_ATTACHMENT = 'leave_attachment'
    COMPANY_POLICY = 'company_policy'
    ANNOUNCEMENT = 'announcement'

# 请假类型枚举
class LeaveTypeEnum(str, enum.Enum):
    ANNUAL = 'annual'
    SICK = 'sick'
    PERSONAL = 'personal'

# 请假状态枚举
class LeaveStatusEnum(str, enum.Enum):
    PENDING_MANAGER = 'pending_manager'
    PENDING_HR = 'pending_hr'
    APPROVED = 'approved'
    REJECTED = 'rejected'

# 部门模型
class Department(Base):
    __tablename__ = 'departments'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    users = relationship('User', back_populates='department')

# 角色模型
class Role(Base):
    __tablename__ = 'roles'
    
    id = Column(Integer, primary_key=True)
    name = Column(Enum(RoleEnum), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    users = relationship('User', back_populates='role')

# 用户模型
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(100), nullable=False)
    name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    department_id = Column(Integer, ForeignKey('departments.id'))
    role_id = Column(Integer, ForeignKey('roles.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    department = relationship('Department', back_populates='users')
    role = relationship('Role', back_populates='users')
    files = relationship('File', back_populates='uploader')
    leave_applications = relationship('LeaveApplication', back_populates='applicant')
    approval_records = relationship('ApprovalRecord', back_populates='approver')
    notifications = relationship('Notification', back_populates='user')

# 文件模型
class File(Base):
    __tablename__ = 'files'
    
    id = Column(Integer, primary_key=True)
    filename = Column(String(255), nullable=False)
    filepath = Column(String(255), nullable=False)
    file_type = Column(Enum(FileTypeEnum), nullable=False)
    uploader_id = Column(Integer, ForeignKey('users.id'))
    department_id = Column(Integer, ForeignKey('departments.id'))
    download_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    uploader = relationship('User', back_populates='files')
    department = relationship('Department')

# 请假申请模型
class LeaveApplication(Base):
    __tablename__ = 'leave_applications'
    
    id = Column(Integer, primary_key=True)
    applicant_id = Column(Integer, ForeignKey('users.id'))
    leave_type = Column(Enum(LeaveTypeEnum), nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    reason = Column(Text, nullable=False)
    attachment_id = Column(Integer, ForeignKey('files.id'))
    status = Column(Enum(LeaveStatusEnum), default=LeaveStatusEnum.PENDING_MANAGER)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    applicant = relationship('User', back_populates='leave_applications')
    attachment = relationship('File')
    approval_records = relationship('ApprovalRecord', back_populates='leave_application')

# 审批记录模型
class ApprovalRecord(Base):
    __tablename__ = 'approval_records'
    
    id = Column(Integer, primary_key=True)
    leave_application_id = Column(Integer, ForeignKey('leave_applications.id'))
    approver_id = Column(Integer, ForeignKey('users.id'))
    status = Column(Enum(LeaveStatusEnum), nullable=False)
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    leave_application = relationship('LeaveApplication', back_populates='approval_records')
    approver = relationship('User', back_populates='approval_records')

# 通知模型
class Notification(Base):
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='notifications')

# JWT 工具
from jose import JWTError, jwt
import hashlib

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def verify_password(plain_password, hashed_password):
    # 使用简单的 MD5 哈希进行验证（仅用于测试）
    return hashlib.md5(plain_password.encode()).hexdigest() == hashed_password

def get_password_hash(password):
    # 使用简单的 MD5 哈希（仅用于测试）
    return hashlib.md5(password.encode()).hexdigest()

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

# 认证依赖
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_active_user(current_user: User = Depends(get_current_user)):
    return current_user

# 创建 FastAPI 应用
app = FastAPI()

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 认证路由
from fastapi import APIRouter
from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/login")
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == login_data.username).first()
    if not user or not verify_password(login_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "user": {
        "id": user.id,
        "username": user.username,
        "name": user.name,
        "email": user.email,
        "role": user.role.name,
        "department_id": user.department_id
    }}

@router.get("/me")
async def get_me(current_user: User = Depends(get_current_active_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role.name,
        "department_id": current_user.department_id
    }

app.include_router(router)

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 初始化数据
from sqlalchemy.orm import Session

@app.on_event("startup")
async def startup_event():
    db = SessionLocal()
    try:
        # 检查是否已有角色数据
        if db.query(Role).count() == 0:
            # 创建角色
            roles = [
                Role(name="employee"),
                Role(name="manager"),
                Role(name="hr")
            ]
            db.add_all(roles)
            db.commit()
        
        # 检查是否已有部门数据
        if db.query(Department).count() == 0:
            # 创建部门
            departments = [
                Department(name="技术部"),
                Department(name="市场部"),
                Department(name="人力资源部")
            ]
            db.add_all(departments)
            db.commit()
        
        # 检查是否已有用户数据
        if db.query(User).count() == 0:
            # 获取角色和部门
            employee_role = db.query(Role).filter(Role.name == "employee").first()
            manager_role = db.query(Role).filter(Role.name == "manager").first()
            hr_role = db.query(Role).filter(Role.name == "hr").first()
            
            tech_dept = db.query(Department).filter(Department.name == "技术部").first()
            market_dept = db.query(Department).filter(Department.name == "市场部").first()
            hr_dept = db.query(Department).filter(Department.name == "人力资源部").first()
            
            # 创建用户
            users = [
                # 技术部员工
                User(username="employee1", password=get_password_hash("123456"), name="张三", email="zhangsan@example.com", department_id=tech_dept.id, role_id=employee_role.id),
                # 技术部主管
                User(username="manager1", password=get_password_hash("123456"), name="李四", email="lisi@example.com", department_id=tech_dept.id, role_id=manager_role.id),
                # 市场部员工
                User(username="employee2", password=get_password_hash("123456"), name="王五", email="wangwu@example.com", department_id=market_dept.id, role_id=employee_role.id),
                # 市场部主管
                User(username="manager2", password=get_password_hash("123456"), name="赵六", email="zhaoliu@example.com", department_id=market_dept.id, role_id=manager_role.id),
                # HR
                User(username="hr1", password=get_password_hash("123456"), name="孙七", email="sunqi@example.com", department_id=hr_dept.id, role_id=hr_role.id)
            ]
            db.add_all(users)
            db.commit()
    finally:
        db.close()

@app.get("/")
async def root():
    return {"message": "OA System Backend API"}

# 运行应用
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
