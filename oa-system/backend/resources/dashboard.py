from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from database import get_db
from models import LeaveApplication, User, Notification
from utils.auth import get_current_active_user
from models.user import RoleEnum
from models.leave import LeaveStatusEnum

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/employee")
async def get_employee_dashboard(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # 今年已请假天数
    start_of_year = datetime(datetime.utcnow().year, 1, 1)
    leave_days = db.query(func.sum(
        func.julianday(LeaveApplication.end_date) - func.julianday(LeaveApplication.start_date) + 1
    )).filter(
        LeaveApplication.applicant_id == current_user.id,
        LeaveApplication.status == LeaveStatusEnum.APPROVED,
        LeaveApplication.start_date >= start_of_year
    ).scalar() or 0
    
    # 待审批的请假申请数
    pending_count = db.query(LeaveApplication).filter(
        LeaveApplication.applicant_id == current_user.id,
        LeaveApplication.status.in_([LeaveStatusEnum.PENDING_MANAGER, LeaveStatusEnum.PENDING_HR])
    ).count()
    
    # 未读通知数
    unread_notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).count()
    
    return {
        "leave_days": leave_days,
        "pending_count": pending_count,
        "unread_notifications": unread_notifications
    }

@router.get("/manager")
async def get_manager_dashboard(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # 待审批的请假申请数
    department_users = db.query(User.id).filter(
        User.department_id == current_user.department_id
    ).all()
    user_ids = [user[0] for user in department_users]
    pending_count = db.query(LeaveApplication).filter(
        LeaveApplication.applicant_id.in_(user_ids),
        LeaveApplication.status == LeaveStatusEnum.PENDING_MANAGER
    ).count()
    
    # 未读通知数
    unread_notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).count()
    
    return {
        "pending_count": pending_count,
        "unread_notifications": unread_notifications
    }

@router.get("/hr")
async def get_hr_dashboard(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # 待 HR 备案的请假申请数
    pending_count = db.query(LeaveApplication).filter(
        LeaveApplication.status == LeaveStatusEnum.PENDING_HR
    ).count()
    
    # 月度请假趋势
    # 获取过去 6 个月的数据
    trends = []
    for i in range(5, -1, -1):
        month_start = datetime(datetime.utcnow().year, datetime.utcnow().month - i, 1)
        if month_start.month == 12 and i > 0:
            month_start = datetime(month_start.year - 1, 12, 1)
        month_end = month_start.replace(day=28) + timedelta(days=4)
        month_end = month_end.replace(day=1) - timedelta(days=1)
        
        count = db.query(LeaveApplication).filter(
            LeaveApplication.status == LeaveStatusEnum.APPROVED,
            LeaveApplication.created_at >= month_start,
            LeaveApplication.created_at <= month_end
        ).count()
        
        trends.append({
            "month": month_start.strftime("%Y-%m"),
            "count": count
        })
    
    # 未读通知数
    unread_notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).count()
    
    return {
        "pending_count": pending_count,
        "trends": trends,
        "unread_notifications": unread_notifications
    }
