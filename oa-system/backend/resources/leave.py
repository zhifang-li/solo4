from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import LeaveApplication, ApprovalRecord, User, Notification
from utils.auth import get_current_active_user
from models.user import RoleEnum
from models.leave import LeaveStatusEnum

router = APIRouter(prefix="/api/leave", tags=["leave"])

@router.post("/apply")
async def apply_leave(
    leave_type: str,
    start_date: str,
    end_date: str,
    reason: str,
    attachment_id: int = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    leave_application = LeaveApplication(
        applicant_id=current_user.id,
        leave_type=leave_type,
        start_date=datetime.fromisoformat(start_date),
        end_date=datetime.fromisoformat(end_date),
        reason=reason,
        attachment_id=attachment_id
    )
    db.add(leave_application)
    db.commit()
    db.refresh(leave_application)
    
    # 发送通知给部门主管
    managers = db.query(User).filter(
        User.role.name == RoleEnum.MANAGER,
        User.department_id == current_user.department_id
    ).all()
    for manager in managers:
        notification = Notification(
            user_id=manager.id,
            title="新的请假申请",
            content=f"{current_user.name} 提交了请假申请，请及时审批"
        )
        db.add(notification)
    db.commit()
    
    return leave_application

@router.get("/list")
async def get_leave_applications(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(LeaveApplication)
    
    # 权限控制
    if current_user.role.name == RoleEnum.EMPLOYEE:
        query = query.filter(LeaveApplication.applicant_id == current_user.id)
    elif current_user.role.name == RoleEnum.MANAGER:
        # 查看本部门的请假申请
        department_users = db.query(User.id).filter(
            User.department_id == current_user.department_id
        ).all()
        user_ids = [user[0] for user in department_users]
        query = query.filter(LeaveApplication.applicant_id.in_(user_ids))
    # HR 可以看到所有请假申请
    
    # 状态过滤
    if status:
        query = query.filter(LeaveApplication.status == status)
    
    applications = query.offset(skip).limit(limit).all()
    return applications

@router.get("/detail/{application_id}")
async def get_leave_detail(
    application_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    application = db.query(LeaveApplication).filter(
        LeaveApplication.id == application_id
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # 权限检查
    if current_user.role.name == RoleEnum.EMPLOYEE and application.applicant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Permission denied")
    if current_user.role.name == RoleEnum.MANAGER:
        applicant = db.query(User).filter(User.id == application.applicant_id).first()
        if applicant.department_id != current_user.department_id:
            raise HTTPException(status_code=403, detail="Permission denied")
    
    # 获取审批记录
    approval_records = db.query(ApprovalRecord).filter(
        ApprovalRecord.leave_application_id == application_id
    ).order_by(ApprovalRecord.created_at).all()
    
    return {
        "application": application,
        "approval_records": approval_records
    }

@router.post("/approve/{application_id}")
async def approve_leave(
    application_id: int,
    comment: str = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    application = db.query(LeaveApplication).filter(
        LeaveApplication.id == application_id
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # 权限检查
    if current_user.role.name == RoleEnum.MANAGER:
        # 只能审批本部门的申请
        applicant = db.query(User).filter(User.id == application.applicant_id).first()
        if applicant.department_id != current_user.department_id:
            raise HTTPException(status_code=403, detail="Permission denied")
        # 只能审批待主管审批的申请
        if application.status != LeaveStatusEnum.PENDING_MANAGER:
            raise HTTPException(status_code=400, detail="Invalid status")
        # 更新状态为待 HR 备案
        application.status = LeaveStatusEnum.PENDING_HR
    elif current_user.role.name == RoleEnum.HR:
        # 只能审批待 HR 备案的申请
        if application.status != LeaveStatusEnum.PENDING_HR:
            raise HTTPException(status_code=400, detail="Invalid status")
        # 更新状态为已通过
        application.status = LeaveStatusEnum.APPROVED
    else:
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # 创建审批记录
    approval_record = ApprovalRecord(
        leave_application_id=application_id,
        approver_id=current_user.id,
        status=application.status,
        comment=comment
    )
    db.add(approval_record)
    
    # 发送通知给申请人
    notification = Notification(
        user_id=application.applicant_id,
        title="请假申请审批结果",
        content=f"您的请假申请已被 {current_user.name} {'批准' if application.status in [LeaveStatusEnum.PENDING_HR, LeaveStatusEnum.APPROVED] else '驳回'}"
    )
    db.add(notification)
    
    # 如果是主管审批通过，发送通知给 HR
    if current_user.role.name == RoleEnum.MANAGER:
        hr_users = db.query(User).filter(User.role.name == RoleEnum.HR).all()
        for hr in hr_users:
            hr_notification = Notification(
                user_id=hr.id,
                title="待 HR 备案的请假申请",
                content=f"{applicant.name} 的请假申请已通过主管审批，请及时备案"
            )
            db.add(hr_notification)
    
    db.commit()
    
    return {"message": "Approval successful"}

@router.post("/reject/{application_id}")
async def reject_leave(
    application_id: int,
    comment: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    application = db.query(LeaveApplication).filter(
        LeaveApplication.id == application_id
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # 权限检查
    if current_user.role.name == RoleEnum.MANAGER:
        # 只能审批本部门的申请
        applicant = db.query(User).filter(User.id == application.applicant_id).first()
        if applicant.department_id != current_user.department_id:
            raise HTTPException(status_code=403, detail="Permission denied")
    elif current_user.role.name != RoleEnum.HR:
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # 更新状态为已驳回
    application.status = LeaveStatusEnum.REJECTED
    
    # 创建审批记录
    approval_record = ApprovalRecord(
        leave_application_id=application_id,
        approver_id=current_user.id,
        status=LeaveStatusEnum.REJECTED,
        comment=comment
    )
    db.add(approval_record)
    
    # 发送通知给申请人
    notification = Notification(
        user_id=application.applicant_id,
        title="请假申请被驳回",
        content=f"您的请假申请已被 {current_user.name} 驳回，原因：{comment}"
    )
    db.add(notification)
    
    db.commit()
    
    return {"message": "Rejection successful"}
