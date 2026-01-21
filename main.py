from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import des helpers Vertica au lieu de SQLAlchemy
from vertica_helpers import (
    get_user_by_email, get_user_by_id, update_user_password,
    create_activity, get_last_failed_attempts, lock_user,
    get_reset_link_by_key, delete_expired_reset_links, create_reset_link,
    delete_reset_link, create_password_reset_entry, create_update_audit_entry,
    get_provider_by_email, get_provider_by_id, update_provider_password, lock_provider, create_provider
)
from utils.password import verify_password, hash_password
from utils.token import generate_reset_key_base64, get_unix_timestamp, get_token_expiry_unix, is_token_expired_unix
from utils.email import send_password_reset_email
import base64
import time
from schemas.auth import LoginRequest
from schemas.password_reset import ForgotPasswordRequest, ResetPasswordRequest, ResetPasswordResponse
from create_vertica_tables import create_tables
import os

# =========================
# App init
# =========================
app = FastAPI()

# =========================
# CORS (Next.js)
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# Create tables on startup
# =========================
@app.on_event("startup")
def startup():
    """Créer automatiquement les tables si elles n'existent pas"""
    try:
        print("Vérification et création des tables...")
        create_tables()
        print("✓ Tables vérifiées/créées avec succès")
    except Exception as e:
        print(f"⚠ Erreur lors de la création des tables: {e}")
        print("Le serveur démarre quand même, mais certaines fonctionnalités peuvent ne pas fonctionner.")

# =========================
# Routes
# =========================
@app.get("/")
def root():
    return {"message": "API is running"}

@app.post("/login")
def login(data: LoginRequest):
    """Login endpoint utilisant vertica-python directement"""
    
    # Récupérer l'utilisateur par email
    user = get_user_by_email(data.email)

    # Email incorrect
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Account locked
    if user.get('user_is_locked'):
        raise HTTPException(status_code=403, detail="Account is locked")

    # ❌ Wrong password
    if not verify_password(data.password, user['user_password']):
        # Enregistrer l'échec de connexion
        create_activity(user['id'], "failed")

        # Get last 3 failed attempts
        last_failed = get_last_failed_attempts(user['id'], 3)

        # Lock account if 3 consecutive failures
        if len(last_failed) >= 3:
            lock_user(user['id'])

        raise HTTPException(status_code=401, detail="Invalid credentials")

    # ✅ Login success
    create_activity(user['id'], "success")

    return {
        "success": True,
        "user_id": user['id']
    }


@app.post("/provider-login")
def provider_login(data: LoginRequest):
    """Login endpoint pour les providers utilisant vertica-python directement"""
    
    # Récupérer le provider par email
    provider = get_provider_by_email(data.email)

    # Email incorrect
    if not provider:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Account locked
    if provider.get('provider_is_locked'):
        raise HTTPException(status_code=403, detail="Account is locked")

    # ❌ Wrong password
    if not verify_password(data.password, provider['provider_password']):
        # Enregistrer l'échec de connexion
        create_activity(provider['id'], "failed")

        # Get last 3 failed attempts
        last_failed = get_last_failed_attempts(provider['id'], 3)

        # Lock account if 3 consecutive failures
        if len(last_failed) >= 3:
            lock_provider(provider['id'])

        raise HTTPException(status_code=401, detail="Invalid credentials")

    # ✅ Login success
    create_activity(provider['id'], "success")

    return {
        "success": True,
        "provider_id": provider['id']
    }


@app.post("/forgot-password", response_model=ResetPasswordResponse)
def forgot_password(data: ForgotPasswordRequest):
    """
    Request a password reset. Sends an email with a reset link.
    Stores reset link in oto_idm_password_reset_link table.
    """
    # Check if user exists
    user = get_user_by_email(data.email)
    
    # Always return success message (security: don't reveal if email exists)
    if not user:
        return ResetPasswordResponse(
            success=True,
            message="If an account with that email exists, a password reset link has been sent."
        )
    
    # Get token expiry minutes from environment (default: 15)
    expiry_minutes = int(os.getenv("RESET_TOKEN_EXPIRY_MINUTES", "15"))
    
    # Generate reset key (Base64 encoded)
    reset_key_base64 = generate_reset_key_base64()
    
    # Get current Unix timestamp
    current_time = get_unix_timestamp()
    
    # Invalidate any existing expired reset links for this user
    expiry_time = current_time - (expiry_minutes * 60)
    delete_expired_reset_links(user['id'], expiry_time)
    
    # Create new reset link in oto_idm_password_reset_link table
    create_reset_link(user['id'], current_time, reset_key_base64)
    
    # Send email with reset link
    try:
        send_password_reset_email(user['user_primary_email'], reset_key_base64)
    except Exception as e:
        # Log error but don't expose it to user
        print(f"Error sending password reset email: {e}")
        # Still return success for security
    
    return ResetPasswordResponse(
        success=True,
        message="If an account with that email exists, a password reset link has been sent."
    )


@app.post("/reset-password", response_model=ResetPasswordResponse)
def reset_password(data: ResetPasswordRequest):
    """
    Reset password using a valid token.
    Updates oto_idm_user, creates entries in oto_idm_password_reset and oto_idm_update_audit.
    """
    # Find the reset link by password_reset_key (Base64 encoded token)
    reset_link = get_reset_link_by_key(data.token)
    
    # Check if reset link exists
    if not reset_link:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token"
        )
    
    # Get token expiry minutes from environment (default: 15)
    expiry_minutes = int(os.getenv("RESET_TOKEN_EXPIRY_MINUTES", "15"))
    
    # Check if token is expired (15 minutes)
    expiry_time = reset_link['password_reset_time'] + (expiry_minutes * 60)
    if is_token_expired_unix(expiry_time):
        # Delete expired link
        delete_reset_link(data.token)
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token"
        )
    
    # Get the user
    user = get_user_by_id(reset_link['login_uuid'])
    
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User account not found"
        )
    
    # Encode the new password in Base64
    encoded_password = hash_password(data.new_password)
    
    # Encode new password in Base64 for oto_idm_password_reset table
    password_new_value_base64 = base64.b64encode(data.new_password.encode('utf-8')).decode('utf-8')
    
    # Get current Unix timestamp
    current_time = get_unix_timestamp()
    
    # Update user password and user_update_time (déverrouille aussi le compte)
    update_user_password(user['id'], encoded_password, current_time)
    
    # Create entry in oto_idm_password_reset table
    create_password_reset_entry(user['id'], current_time, password_new_value_base64)
    
    # Create entry in oto_idm_update_audit table (action 1 = Password Reset)
    create_update_audit_entry(user['id'], 1, current_time)
    
    return ResetPasswordResponse(
        success=True,
        message="Password has been reset successfully"
    )


@app.post("/provider-forgot-password", response_model=ResetPasswordResponse)
def provider_forgot_password(data: ForgotPasswordRequest):
    """
    Request a password reset for providers. Sends an email with a reset link.
    Stores reset link in oto_idm_password_reset_link table.
    """
    # Check if provider exists
    provider = get_provider_by_email(data.email)
    
    # Always return success message (security: don't reveal if email exists)
    if not provider:
        return ResetPasswordResponse(
            success=True,
            message="If an account with that email exists, a password reset link has been sent."
        )
    
    # Get token expiry minutes from environment (default: 15)
    expiry_minutes = int(os.getenv("RESET_TOKEN_EXPIRY_MINUTES", "15"))
    
    # Generate reset key (Base64 encoded)
    reset_key_base64 = generate_reset_key_base64()
    
    # Get current Unix timestamp
    current_time = get_unix_timestamp()
    
    # Invalidate any existing expired reset links for this provider
    expiry_time = current_time - (expiry_minutes * 60)
    delete_expired_reset_links(provider['id'], expiry_time)
    
    # Create new reset link in oto_idm_password_reset_link table
    create_reset_link(provider['id'], current_time, reset_key_base64)
    
    # Send email with reset link
    try:
        send_password_reset_email(provider['provider_primary_email'], reset_key_base64, is_provider=True)
    except Exception as e:
        # Log error but don't expose it to user
        print(f"Error sending password reset email: {e}")
        # Still return success for security
    
    return ResetPasswordResponse(
        success=True,
        message="If an account with that email exists, a password reset link has been sent."
    )


@app.post("/provider-reset-password", response_model=ResetPasswordResponse)
def provider_reset_password(data: ResetPasswordRequest):
    """
    Reset password for providers using a valid token.
    Updates oto_idm_provider, creates entries in oto_idm_password_reset and oto_idm_update_audit.
    Uses update_action 2 for providers.
    """
    # Find the reset link by password_reset_key (Base64 encoded token)
    reset_link = get_reset_link_by_key(data.token)
    
    # Check if reset link exists
    if not reset_link:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token"
        )
    
    # Get token expiry minutes from environment (default: 15)
    expiry_minutes = int(os.getenv("RESET_TOKEN_EXPIRY_MINUTES", "15"))
    
    # Check if token is expired (15 minutes)
    expiry_time = reset_link['password_reset_time'] + (expiry_minutes * 60)
    if is_token_expired_unix(expiry_time):
        # Delete expired link
        delete_reset_link(data.token)
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token"
        )
    
    # Get the provider
    provider = get_provider_by_id(reset_link['login_uuid'])
    
    if not provider:
        raise HTTPException(
            status_code=404,
            detail="Provider account not found"
        )
    
    # Encode the new password in Base64
    encoded_password = hash_password(data.new_password)
    
    # Encode new password in Base64 for oto_idm_password_reset table
    password_new_value_base64 = base64.b64encode(data.new_password.encode('utf-8')).decode('utf-8')
    
    # Get current Unix timestamp
    current_time = get_unix_timestamp()
    
    # Update provider password and provider_update_time (déverrouille aussi le compte)
    update_provider_password(provider['id'], encoded_password, current_time)
    
    # Create entry in oto_idm_password_reset table
    create_password_reset_entry(provider['id'], current_time, password_new_value_base64)
    
    # Create entry in oto_idm_update_audit table (action 2 = Provider Password Reset)
    create_update_audit_entry(provider['id'], 2, current_time)
    
    return ResetPasswordResponse(
        success=True,
        message="Password has been reset successfully"
    )
