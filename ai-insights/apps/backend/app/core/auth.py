import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, jwk
from jose.exceptions import JOSEError
from typing import Dict, Any
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.crud import crud_user
from app.models.user import User

# Caching for the JWKS
_jwks_cache = None

reusable_oauth2 = HTTPBearer(
    scheme_name="Authorization"
)

async def get_jwks() -> Dict[str, Any]:
    """
    Retrieves and caches the JSON Web Key Set (JWKS) from Clerk's issuer URL.
    """
    global _jwks_cache
    if _jwks_cache:
        return _jwks_cache

    async with httpx.AsyncClient() as client:
        # Construct the JWKS URL from the issuer
        jwks_url = f"{settings.CLERK_JWT_ISSUER}/.well-known/jwks.json"
        response = await client.get(jwks_url)
        response.raise_for_status()
        _jwks_cache = response.json()
        return _jwks_cache

async def get_current_user(
    db: Session = Depends(get_db),
    token: HTTPAuthorizationCredentials = Depends(reusable_oauth2)
) -> User:
    """
    Dependency to get the current user from a Clerk JWT.
    """
    try:
        jwks = await get_jwks()
        unverified_header = jwt.get_unverified_header(token.credentials)
        rsa_key = {}
        for key in jwks["keys"]:
            if key["kid"] == unverified_header["kid"]:
                rsa_key = {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"]
                }
        if not rsa_key:
            raise HTTPException(status_code=401, detail="Unable to find appropriate key")

        payload = jwt.decode(
            token.credentials,
            rsa_key,
            algorithms=["RS256"],
            issuer=settings.CLERK_JWT_ISSUER,
            options={"verify_at_hash": False} # No at_hash for Clerk tokens
        )

        user_id = payload.get("sub")
        email = payload.get("email") # Assuming email is in the token
        if not user_id or not email:
            raise HTTPException(status_code=401, detail="Invalid token claims")

        # Get or create the user in our local database
        user = crud_user.user.get_or_create(db, user_id=user_id, email=email)
        return user

    except JOSEError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not validate credentials: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during authentication: {e}"
        )
