from fastapi import FastAPI, HTTPException, Depends, APIRouter
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from pydantic import BaseModel
import google.auth.transport.requests
import google.oauth2.id_token
import jwt
from datetime import datetime, timedelta
from routes.functions.get_users import get_users
import os
from dotenv import load_dotenv
load_dotenv()





auth_router = APIRouter(
    prefix="/auth", 
    tags=["Authentication"]
)
security = HTTPBearer()

# Use consistent secret key
# JWT_SECRET_KEY = "6be0f8b0d65f4ba5ac9e2aad95efc1e7f1d8a03bbed42b6d363ea066d390a308"
# GOOGLE_CLIENT_ID = "11965125130-vff7b14uuogqtl5ti5i1o27bfjpa3u29.apps.googleusercontent.com"

JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
GOOGLE_CLIENT_ID = os.environ["GOOGLE_CLIENT_ID"]

# Pydantic models
class GoogleLoginRequest(BaseModel):
    credential: str

class LoginResponse(BaseModel):
    access_token: str
    user: dict

# 1. POST /auth/google - Google OAuth login
@auth_router.post("/google", response_model=LoginResponse)
async def google_login(request: GoogleLoginRequest):
    try:
        print(f"Received credential: {request.credential[:50]}...")  # Debug log
        
        # Verify Google OAuth token
        idinfo = google.oauth2.id_token.verify_token(
            request.credential,
            google.auth.transport.requests.Request(),
            audience=GOOGLE_CLIENT_ID
        )
        
        print(f"Google token verified for user: {idinfo.get('email')}")  # Debug log
        
        # Extract user info from Google token
        user_data = {
            "id": idinfo["sub"],
            "email": idinfo["email"],
            "name": idinfo["name"],
            "picture": idinfo.get("picture", "")
        }
        
        # Create your own JWT token
        access_token = create_access_token(user_data)
        print(f"Access token created: {access_token[:50]}...")  # Debug log
        user = get_users(idinfo.get('email'))
       
            
        print(f"Available users: {user}")  # Debug log

        print(f"Access token created for user: {user['id']}")  # Debug log

        print(f"Access token created for user: {user['email']}")  # Debug log
        
        return LoginResponse(
            access_token=access_token,
            user=user
        )
        
    except ValueError as e:
        print(f"Google token verification failed: {str(e)}")  # Debug log
        raise HTTPException(status_code=401, detail=f"Invalid Google token: {str(e)}")
    except Exception as e:
        print(f"Unexpected error in google_login: {str(e)}")  # Debug log
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# 2. GET /auth/verify - Verify JWT token
@auth_router.get("/verify")
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=["HS256"])

        print(f"Token verified for user: {payload['user']['email']}")  # Debug log
        
        return {
            "valid": True,
            "user": payload["user"]
        }
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

# 3. POST /auth/logout - Logout (token invalidation)
@auth_router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    return {"message": "Logged out successfully"}

# Helper function to create JWT tokens
def create_access_token(user_data: dict):
    expire = datetime.utcnow() + timedelta(hours=24)
    payload = {
        "user": user_data,
        "exp": expire,
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm="HS256")

# Health check endpoint
@auth_router.get("/health")
async def health_check():
    return {"status": "ok", "message": "Auth service is running"}