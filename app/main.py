import json
import datetime

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import models, schemas
from .config import settings
from .database import engine, get_db, Base
from .auth import hash_password, verify_password, create_access_token, get_current_user
from .extraction import extract_document, ExtractionError
from .rules_engine import run_comparison

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Manifest Check API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


# ---------- Auth ----------

@app.post("/auth/register", response_model=schemas.Token)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(400, "An account with this email already exists.")
    # First registered user becomes admin; adjust to your org's needs.
    is_first_user = db.query(models.User).count() == 0
    user = models.User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role="admin" if is_first_user else "operator",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id)
    return schemas.Token(access_token=token, full_name=user.full_name, role=user.role)


@app.post("/auth/login", response_model=schemas.Token)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password.")
    token = create_access_token(user.id)
    return schemas.Token(access_token=token, full_name=user.full_name, role=user.role)


# ---------- Checks ----------

@app.post("/checks/run", response_model=schemas.CheckRunResponse)
async def run_check(
    payload: schemas.CheckRunRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if payload.draft.is_empty():
        raise HTTPException(400, "Draft B/L is required to run a check.")

    try:
        draft_data = await extract_document(payload.draft)
        invoice_data = await extract_document(payload.invoice) if payload.invoice and not payload.invoice.is_empty() else None
        containers_data = await extract_document(payload.containers) if payload.containers and not payload.containers.is_empty() else None
        previous_data = await extract_document(payload.previous) if payload.previous and not payload.previous.is_empty() else None
    except ExtractionError as e:
        raise HTTPException(502, f"Extraction failed: {e}")

    verdict, errors, warnings, categories = run_comparison(draft_data, invoice_data, containers_data, previous_data)

    check = models.CheckRun(
        user_id=current_user.id,
        verdict=verdict,
        error_count=errors,
        warning_count=warnings,
        draft_bl_number=draft_data.get("bl_number"),
        draft_extracted=json.dumps(draft_data),
        invoice_extracted=json.dumps(invoice_data) if invoice_data else None,
        containers_extracted=json.dumps(containers_data) if containers_data else None,
        previous_extracted=json.dumps(previous_data) if previous_data else None,
        result_json=json.dumps(categories),
    )
    db.add(check)
    db.commit()
    db.refresh(check)

    return schemas.CheckRunResponse(
        id=check.id,
        verdict=verdict,
        error_count=errors,
        warning_count=warnings,
        categories=categories,
        created_at=check.created_at.isoformat(),
    )


@app.get("/checks", response_model=list[schemas.CheckRunSummary])
def list_checks(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    checks = db.query(models.CheckRun).order_by(models.CheckRun.created_at.desc()).limit(200).all()
    out = []
    for c in checks:
        out.append(schemas.CheckRunSummary(
            id=c.id,
            created_at=c.created_at.isoformat(),
            verdict=c.verdict,
            error_count=c.error_count,
            warning_count=c.warning_count,
            draft_bl_number=c.draft_bl_number,
            user_full_name=c.user.full_name if c.user else None,
        ))
    return out


@app.get("/checks/{check_id}", response_model=schemas.CheckRunResponse)
def get_check(
    check_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    c = db.query(models.CheckRun).filter(models.CheckRun.id == check_id).first()
    if not c:
        raise HTTPException(404, "Check not found.")
    return schemas.CheckRunResponse(
        id=c.id,
        verdict=c.verdict,
        error_count=c.error_count,
        warning_count=c.warning_count,
        categories=json.loads(c.result_json),
        created_at=c.created_at.isoformat(),
    )
