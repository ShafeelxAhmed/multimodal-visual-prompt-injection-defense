import os

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.auth.google import oauth
from app.auth.jwt import create_access_token, decode_access_token


router = APIRouter(prefix="/auth", tags=["Authentication"])

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
GOOGLE_REDIRECT_URI = os.getenv(
    "GOOGLE_REDIRECT_URI",
    "http://localhost:8000/auth/google/callback",
)


@router.get("/google")
async def google_login(request: Request):
    """
    Redirect the user to Google's OAuth login page.
    """
    redirect_uri = GOOGLE_REDIRECT_URI

    return await oauth.google.authorize_redirect(
        request,
        redirect_uri,
    )


@router.get("/google/callback")
async def google_callback(request: Request):
    """
    Handle Google's OAuth callback, create a DeepSight JWT,
    and store it in an HttpOnly cookie.
    """
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as exc:
        raise HTTPException(
            status_code=401,
            detail="Google authentication failed",
        ) from exc

    userinfo = token.get("userinfo")

    if not userinfo:
        try:
            userinfo = await oauth.google.userinfo(token=token)
        except Exception as exc:
            raise HTTPException(
                status_code=401,
                detail="Could not retrieve Google user information",
            ) from exc

    email = userinfo.get("email")

    if not email:
        raise HTTPException(
            status_code=400,
            detail="Google account did not provide an email address",
        )

    user_data = {
        "sub": email,
        "email": email,
        "name": userinfo.get("name"),
        "picture": userinfo.get("picture"),
    }

    access_token = create_access_token(user_data)

    response = RedirectResponse(
        url=f"{FRONTEND_URL}/playground",
        status_code=302,
    )

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,  # True when using HTTPS in production
        samesite="lax",
        max_age=60 * 60,
        path="/",
    )

    return response


@router.get("/me")
async def get_current_user(request: Request):
    """
    Return the currently authenticated DeepSight user.
    """
    token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
        )

    try:
        payload = decode_access_token(token)
    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token",
        ) from exc

    return {
        "email": payload.get("email"),
        "name": payload.get("name"),
        "picture": payload.get("picture"),
    }


@router.post("/logout")
async def logout():
    """
    Remove the authentication cookie.
    """
    response = RedirectResponse(
        url=f"{FRONTEND_URL}/",
        status_code=303,
    )

    response.delete_cookie(
        key="access_token",
        path="/",
    )

    return response