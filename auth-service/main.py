
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="AuthService")

USERS = {
    "alice@example.com": {"password": "alice123", "id": 1},
    "bob@example.com": {"password": "bob123", "id": 2},
}


class LoginRequest(BaseModel):
    email: str
    password: str


@app.post("/login")
async def login(payload: LoginRequest):
    user = USERS.get(payload.email)

    if not user or user["password"] != payload.password:
        return JSONResponse(
            {"message": "invalid credentials"},
            status_code=401,
        )

    token = f"fake-token-for-{payload.email}"

    return {
        "accessToken": token,
        "userId": user["id"],
    }


@app.get("/whoami")
async def whoami(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        return JSONResponse(
            {"error": "missing or invalid token"},
            status_code=401,
        )

    token = authorization.removeprefix("Bearer ").strip()
    email = token.replace("fake-token-for-", "")

    if email not in USERS or token != f"fake-token-for-{email}":
        return JSONResponse(
            {"error": "invalid token"},
            status_code=401,
        )

    return {"email": email}
