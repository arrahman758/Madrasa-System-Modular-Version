from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

# اپنی فائلوں سے درست امپورٹ کریں
from ..database import get_session
from ..models import Admin
# اب ہم 'auth.py' سے وہ چیزیں اٹھا رہے ہیں جو ہم نے اوپر لکھی ہیں
from ..auth import verify_password, create_access_token, get_password_hash

router = APIRouter(
    tags=["Authentication"]
)

@router.post("/register-admin/")
def register_admin(admin: Admin, session: Session = Depends(get_session)):
    existing_admin = session.exec(select(Admin).where(Admin.username == admin.username)).first()
    if existing_admin:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    admin.hashed_password = get_password_hash(admin.hashed_password)
    session.add(admin)
    session.commit()
    return {"message": "Admin created successfully"}

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    statement = select(Admin).where(Admin.username == form_data.username)
    admin = session.exec(statement).first()
    
    if not admin or not verify_password(form_data.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": admin.username})
    return {"access_token": access_token, "token_type": "bearer"}