from user_manager import (
    create_user,
    authenticate_user, 
    store_refresh_token, 
    rotate_refresh_token,
    revoke_refresh_token
)
from fastapi import FastAPI, HTTPException, Cookie
from pydantic import BaseModel
from datetime import date
from lead_tracker_mini import LeadTracker
from security import (create_access_token, verify_access_token, generate_refresh_token)
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Response
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()
bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = credentials.credentials

    try:
        payload = verify_access_token(token)
        return payload

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )
@app.get("/protected")
def protected_route(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "You are authenticated!",
        "user": current_user
    }
    
tracker = LeadTracker()

BASE_DIR = Path(__file__).resolve().parent

STATIC_DIR = BASE_DIR / "static"

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(STATIC_DIR / "index.html")


class LeadCreate(BaseModel):
    prospect: str
    product: str
    last_contacted: date
    phone_number: str | None=None

class LeadUpdate(BaseModel):
    prospect: str
    product: str
    last_contacted: date
    phone_number: str | None=None

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

@app.post("/register", status_code=201)
def register_user(user: UserCreate):
    try:
        user_id = create_user(
            user.username,
            user.email,
            user.password
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "message": "User registered successfully",
        "user_id": user_id
    }

@app.post("/login")
def login_user(user: UserLogin, response: Response):
    try:
        authenticated_user = authenticate_user(
            user.email,
            user.password
        )
    except ValueError as e:
        raise HTTPException(
            status_code=401, 
            detail=str(e))

    user_id = authenticated_user[0]

    access_token = create_access_token(
        data = {
            "sub": str(user_id),
            "username": authenticated_user[1]
        }
    )

    refresh_token = generate_refresh_token()

    store_refresh_token(user_id, refresh_token)

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/"
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.post("/refresh")
def refresh_access_token(
    response: Response,
    refresh_token: str | None = Cookie(default=None)
):

    if refresh_token is None:
        raise HTTPException(
            status_code=401,
            detail="Refresh token missing"
        )

    new_refresh_token = generate_refresh_token()

    user = rotate_refresh_token(
        refresh_token,
        new_refresh_token)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    user_id = user[0]
    username = user[1]

    new_access_token = create_access_token(
        data={
            "sub": str(user_id),
            "username": username
        }
    )

    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/"
    )

    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }

@app.post("/logout")
def logout_user(
    response: Response,
    refresh_token: str | None = Cookie(default=None)
):

    if refresh_token is not None:
        revoke_refresh_token(refresh_token)

    response.delete_cookie(
        key="refresh_token",
        httponly=True,
        secure=False,
        samesite="lax",
        path="/"
    )

    return {
        "message": "Successfully logged out"
    }  
    
@app.get("/leads")
def get_leads(
    current_user: dict = Depends(get_current_user)
):
    user_id = int(current_user["sub"])

    return [
        lead.to_dict() for lead in tracker.view_all_leads(user_id)
    ]

@app.get("/leads/search")
def search_leads(
    prospect: str,
    current_user: dict = Depends(get_current_user)
    ):

    user_id = int(current_user["sub"])

    try:
        leads = tracker.search_lead_by_prospect(prospect, user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return [lead.to_dict() for lead in leads]

@app.get("/leads/{lead_id}")
def get_lead(
    lead_id: int,
    current_user: dict = Depends(get_current_user)
    ):

    user_id = int(current_user["sub"])

    try:
        lead = tracker.get_lead(lead_id, user_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return lead.to_dict()

@app.post("/leads", status_code=201)
def create_lead(
    lead: LeadCreate,
    current_user: dict = Depends(get_current_user)
    ):
    
    user_id = int(current_user["sub"])

    try:
        message = tracker.add_lead(
            lead.prospect, 
            lead.product, 
            lead.last_contacted,
            user_id,
            lead.phone_number
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": message}

@app.put("/leads/{lead_id}")
def update_lead(
    lead_id: int, 
    lead: LeadUpdate,
    current_user: dict = Depends(get_current_user)
    ):

    user_id = int(current_user["sub"])

    try:
        message = tracker.update_lead(
            lead_id,
            lead.prospect,
            lead.product,
            lead.last_contacted,
            user_id,
            lead.phone_number
        )

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"message": message}

@app.delete("/leads/{lead_id}")
def delete_lead(
    lead_id: int,
    current_user: dict = Depends(get_current_user)
    ):

    user_id = int(current_user["sub"])

    try:
        message = tracker.delete_lead(lead_id, user_id)

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"message": message}
