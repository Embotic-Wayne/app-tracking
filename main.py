from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db import get_db
from app import models, schemas
from app.security import hash_password, verify_password, create_access_token
from app.deps import get_current_user

app = FastAPI(title="Internship Application Tracker", version="0.3.0")


@app.get("/health")
def health_check():
    return {"status": "ok"}


# ---------- AUTH ROUTES ----------

@app.post("/auth/signup", response_model=schemas.UserOut, status_code=201)
def signup(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        email=user_in.email,
        password_hash=hash_password(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    # store user id in "sub"
    token = create_access_token({"sub": str(user.id)})
    return schemas.Token(access_token=token)


# ---------- APPLICATION ROUTES (PROTECTED) ----------

@app.post("/applications", response_model=schemas.ApplicationOut)
def create_application(
    app_data: schemas.ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_app = models.Application(
        user_id=current_user.id,
        company=app_data.company,
        role=app_data.role,
        status=app_data.status,
        link=str(app_data.link) if app_data.link else None,
        notes=app_data.notes,
        date_applied=app_data.date_applied,
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app


@app.get("/applications", response_model=list[schemas.ApplicationOut])
def list_applications(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Application)
        .filter(models.Application.user_id == current_user.id)
        .order_by(models.Application.id.desc())
        .all()
    )


@app.get("/applications/{app_id}", response_model=schemas.ApplicationOut)
def get_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    app_item = (
        db.query(models.Application)
        .filter(models.Application.id == app_id, models.Application.user_id == current_user.id)
        .first()
    )
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found")
    return app_item


@app.patch("/applications/{app_id}", response_model=schemas.ApplicationOut)
def update_application(
    app_id: int,
    updates: schemas.ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    app_item = (
        db.query(models.Application)
        .filter(models.Application.id == app_id, models.Application.user_id == current_user.id)
        .first()
    )
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found")

    update_data = updates.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        if key == "link" and value is not None:
            value = str(value)
        setattr(app_item, key, value)

    db.commit()
    db.refresh(app_item)
    return app_item


@app.delete("/applications/{app_id}", status_code=204)
def delete_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    app_item = (
        db.query(models.Application)
        .filter(models.Application.id == app_id, models.Application.user_id == current_user.id)
        .first()
    )
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(app_item)
    db.commit()
    return
