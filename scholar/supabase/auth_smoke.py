"""Interactive staging acceptance test. No credentials are written to disk."""
import getpass
import json
import re
import secrets
import string
import urllib.error
import urllib.request

BASE = "https://mdknugxofamcvjbxyhcy.supabase.co"


def request(path, key, payload=None, token=None, method="POST"):
    headers = {"apikey": key, "Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, headers=headers, method=method,
                                 data=None if payload is None else json.dumps(payload).encode())
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        try:
            return error.code, json.load(error)
        except ValueError:
            return error.code, {}


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)
    print("PASS: " + message)


def main():
    print("UYM Scholar STAGING — use a fresh YTU student email you control.")
    key = getpass.getpass("Supabase publishable key: ").strip()
    if not key.startswith("sb_publishable_"):
        raise SystemExit("Use the publishable key, never a service-role or secret key.")
    email = input("Student email: ").strip().lower()
    if not re.fullmatch(r"[^@\s]+@std\.yildiz\.edu\.tr", email):
        raise SystemExit("A YTU student email is required.")
    password = "Aa1!" + "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(24))
    status, body = request("/auth/v1/signup", key,
                           {"email": "scholar-" + secrets.token_hex(8) + "@example.invalid", "password": password})
    require(status == 403 and "YTU student email required" in str(body),
            "Non-YTU signup rejected by the configured hook")
    status, body = request("/auth/v1/signup", key, {"email": email, "password": password})
    require(status in (200, 201) and not body.get("access_token") and not body.get("session"),
            "Signup accepted without an authenticated session")
    print("Check your university inbox (including spam). Do not share the code.")
    otp = getpass.getpass("Six-digit signup OTP: ").strip()
    require(bool(re.fullmatch(r"[0-9]{6}", otp)), "OTP format")
    status, body = request("/auth/v1/verify", key, {"email": email, "token": otp, "type": "signup"})
    require(status == 200 and bool(body.get("access_token")), "OTP verification returns session")
    status, body = request("/auth/v1/token?grant_type=password", key, {"email": email, "password": password})
    require(status == 200 and bool(body.get("access_token")), "Password login")
    token = body["access_token"]
    status, body = request("/rest/v1/rpc/scholar_verified_student", key, {}, token)
    require(status == 200 and body is True, "Verified student RPC")
    status, body = request("/rest/v1/rpc/scholar_has_library_access", key, {}, token)
    require(status == 200 and body is False, "No library entitlement on fresh account")
    status, body = request("/rest/v1/scholar_releases?select=book_id,version", key, token=token, method="GET")
    require(status == 200 and body == [], "Unentitled release query empty")
    print("Acceptance passed. Test account remains; remove it in the staging Auth Users dashboard.")
    print("Generated password was not stored. Use password recovery if retaining this account.")


if __name__ == "__main__":
    main()
