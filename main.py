from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app import models, schemas

app = FastAPI(title="Internship Application Tracker", version="0.2.0")

# Create tables (simple version, no migrations yet)
Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/applications", response_model=schemas.ApplicationOut)
def create_application(app_data: schemas.ApplicationCreate, db: Session = Depends(get_db)):
    new_app = models.Application(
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
def list_applications(db: Session = Depends(get_db)):
    return db.query(models.Application).all()


@app.get("/applications/{app_id}", response_model=schemas.ApplicationOut)
def get_application(app_id: int, db: Session = Depends(get_db)):
    app_item = db.query(models.Application).filter(models.Application.id == app_id).first()
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found")
    return app_item


@app.patch("/applications/{app_id}", response_model=schemas.ApplicationOut)
def update_application(app_id: int, updates: schemas.ApplicationUpdate, db: Session = Depends(get_db)):
    app_item = db.query(models.Application).filter(models.Application.id == app_id).first()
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
def delete_application(app_id: int, db: Session = Depends(get_db)):
    app_item = db.query(models.Application).filter(models.Application.id == app_id).first()
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(app_item)
    db.commit()
    return
