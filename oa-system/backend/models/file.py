from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base

class FileTypeEnum(str, enum.Enum):
    LEAVE_ATTACHMENT = 'leave_attachment'
    COMPANY_POLICY = 'company_policy'
    ANNOUNCEMENT = 'announcement'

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
