from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base

class LeaveTypeEnum(str, enum.Enum):
    ANNUAL = 'annual'
    SICK = 'sick'
    PERSONAL = 'personal'

class LeaveStatusEnum(str, enum.Enum):
    PENDING_MANAGER = 'pending_manager'
    PENDING_HR = 'pending_hr'
    APPROVED = 'approved'
    REJECTED = 'rejected'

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
