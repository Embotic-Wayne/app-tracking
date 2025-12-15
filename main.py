from datetime import date
from typing import Optional, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

app = FastAPI(
    title="Internship Application Tracker",
    version="0.1.0",
)


# ---------- Pydantic models (request/response shapes) ----------

class ApplicationBase(BaseModel):
    company: str
    role: str
    status: str = "applied"  # e.g. "applied", "oa", "interview", "offer", "rejected"
    link: Optional[HttpUrl] = None  # job posting link
    notes: Optional[str] = None
    date_applied: date


class Application(ApplicationBase):
    id: int  # server-generated


class ApplicationUpdate(BaseModel):
    # All fields are optional for PATCH (partial update)
    company: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None
    link: Optional[HttpUrl] = None
    notes: Optional[str] = None
    date_applied: Optional[date] = None


# ---------- In-memory "database" ----------

applications: List[Application] = []
next_id: int = 1


# ---------- Routes ----------

@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/applications", response_model=Application)
def create_application(app_data: ApplicationBase):
    """
    Create a new internship application.
    """
    global next_id

    new_app = Application(
        id=next_id,
        **app_data.model_dump()
    )
    applications.append(new_app)
    next_id += 1

    return new_app


@app.get("/applications", response_model=List[Application])
def list_applications():
    """
    List all internship applications.
    """
    return applications


@app.get("/applications/{app_id}", response_model=Application)
def get_application(app_id: int):
    """
    Get a single application by its ID.
    """
    for app_item in applications:
        if app_item.id == app_id:
            return app_item

    raise HTTPException(status_code=404, detail="Application not found")


@app.patch("/applications/{app_id}", response_model=Application)
def update_application(app_id: int, updates: ApplicationUpdate):
    """
    Partially update an existing application (e.g. status, notes).
    Only the fields you send will be changed.
    """
    for index, app_item in enumerate(applications):
        if app_item.id == app_id:
            # Start from the existing data
            current_data = app_item.model_dump()
            # Only include fields the client actually sent
            update_data = updates.model_dump(exclude_unset=True)
            # Merge them (new values overwrite old ones)
            current_data.update(update_data)

            updated_app = Application(**current_data)
            applications[index] = updated_app
            return updated_app

    raise HTTPException(status_code=404, detail="Application not found")


@app.delete("/applications/{app_id}", status_code=204)
def delete_application(app_id: int):
    """
    Delete an application by its ID.
    """
    for index, app_item in enumerate(applications):
        if app_item.id == app_id:
            applications.pop(index)
            # 204 = No Content (nothing in the response body)
            return

    raise HTTPException(status_code=404, detail="Application not found")
