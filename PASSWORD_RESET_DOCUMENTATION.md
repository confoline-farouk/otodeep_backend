# Password Reset Implementation - Updated Documentation

## Overview
This feature allows users to request a password reset via email. A secure link with a Base64-encoded token is sent, allowing them to set a new password. The implementation uses Vertica database with direct `vertica-python` connections and Base64 encoding for password storage.

## Architecture

### Database Schema (Vertica - Schema: `od_idm`)

#### 1. `oto_idm_user` Table
- `id`: UUID (primary key)
- `user_primary_email`: VARCHAR(100) - unique, indexed
- `user_password`: VARCHAR(1000) - Base64 encoded password
- `user_is_locked`: BOOLEAN
- `user_create_time`: INTEGER (Unix timestamp)
- `user_update_time`: INTEGER (Unix timestamp)
- Other fields: user_name, user_full_name, user_address, etc.

#### 2. `oto_idm_password_reset_link` Table
- `id`: UUID (primary key)
- `login_uuid`: UUID (foreign key to `oto_idm_user.id`)
- `password_reset_time`: INTEGER (Unix timestamp)
- `password_reset_key`: VARCHAR(1000) - Base64 encoded reset token (unique, indexed)

#### 3. `oto_idm_password_reset` Table
- `id`: UUID (primary key)
- `login_uuid`: UUID (foreign key to `oto_idm_user.id`)
- `password_reset_time`: INTEGER (Unix timestamp)
- `password_new_value`: VARCHAR(1000) - Base64 encoded new password

#### 4. `oto_idm_update_audit` Table
- `id`: UUID (primary key)
- `login_uuid`: UUID (foreign key to `oto_idm_user.id`)
- `update_action`: INTEGER (1 = Password Reset)
- `update_time`: INTEGER (Unix timestamp)

#### 5. `oto_idm_activities` Table
- `id`: UUID (primary key)
- `login_uuid`: UUID (foreign key to `oto_idm_user.id`)
- `login_time`: TIMESTAMP
- `login_state`: VARCHAR (success | failed)

---

## Required Components

### 1. Database Models

**File**: `backend/models/password_reset_link.py`
- Model: `OtoIDMPasswordResetLink`
- Schema: `od_idm`
- Fields: id (UUID), login_uuid (UUID FK), password_reset_time (Integer), password_reset_key (String 1000, Base64)

**File**: `backend/models/password_reset.py`
- Model: `OtoIDMPasswordReset`
- Schema: `od_idm`
- Fields: id (UUID), login_uuid (UUID FK), password_reset_time (Integer), password_new_value (String 1000, Base64)

**File**: `backend/models/update_audit.py`
- Model: `OtoIDMUpdateAudit`
- Schema: `od_idm`
- Fields: id (UUID), login_uuid (UUID FK), update_action (Integer), update_time (Integer)

**File**: `backend/models/user.py`
- Model: `OtoIDMUser`
- Schema: `od_idm`
- Fields: id (UUID), user_primary_email, user_password (Base64), user_is_locked, user_create_time, user_update_time

### 2. Pydantic Schemas

**File**: `backend/schemas/password_reset.py`
- `ForgotPasswordRequest`: email (EmailStr)
- `ResetPasswordRequest`: token (str), new_password (str)
- `ResetPasswordResponse`: success (bool), message (str)

### 3. Email Service

**File**: `backend/utils/email.py`
- Function: `send_password_reset_email(email: str, reset_token: str)`
- SMTP configuration via environment variables
- **Email Content**: English language, button-only (no text link)
- Button text: "Reset My Password"
- Expiration notice: "This link will expire in 15 minutes"

### 4. Token Utilities

**File**: `backend/utils/token.py`
- `generate_reset_key_base64()`: generates secure token and encodes in Base64
- `get_unix_timestamp()`: returns current Unix timestamp
- `get_token_expiry_unix(minutes)`: calculates expiration as Unix timestamp
- `is_token_expired_unix(expires_at_unix)`: checks expiration using Unix timestamp

### 5. Password Utilities

**File**: `backend/utils/password.py`
- `hash_password(password)`: encodes password in Base64 (no bcrypt)
- `verify_password(plain_password, base64_encoded_password)`: decodes Base64 and compares directly

### 6. Vertica Connection & Helpers

**File**: `backend/vertica_connection.py`
- `get_vertica_connection()`: context manager for Vertica connections
- Uses `vertica-python` library directly
- Configuration from `DATABASE_URL` environment variable

**File**: `backend/vertica_helpers.py`
- Helper functions for all database operations:
  - `get_user_by_email()`, `get_user_by_id()`
  - `create_activity()`, `get_last_failed_attempts()`, `lock_user()`
  - `get_reset_link_by_key()`, `create_reset_link()`, `delete_reset_link()`
  - `create_password_reset_entry()`, `create_update_audit_entry()`
  - `update_user_password()`, `create_user()`

### 7. API Endpoints

**File**: `backend/main.py`

**POST `/forgot-password`**
- Receives: `ForgotPasswordRequest` (email)
- Process:
  1. Check if user exists by `user_primary_email`
  2. Generate Base64 reset key using `generate_reset_key_base64()`
  3. Get current Unix timestamp
  4. Delete expired reset links for the user
  5. Create new entry in `oto_idm_password_reset_link` table
  6. Send email with reset link (button only)
- Returns: `ResetPasswordResponse` (always success for security)

**POST `/reset-password`**
- Receives: `ResetPasswordRequest` (token, new_password)
- Process:
  1. Find reset link by `password_reset_key` (Base64 token)
  2. Validate token existence and expiration (15 minutes)
  3. Get user by `login_uuid`
  4. Encode new password in Base64 using `hash_password()`
  5. Update `user_password` and `user_update_time` in `oto_idm_user`
  6. Create entry in `oto_idm_password_reset` table (Base64 encoded password)
  7. Create entry in `oto_idm_update_audit` table (action = 1)
  8. Unlock user account (`user_is_locked = False`)
- Returns: `ResetPasswordResponse` (success message)

**POST `/login`**
- Uses Vertica helpers for authentication
- Records login activities in `oto_idm_activities`
- Locks account after 3 consecutive failed attempts

### 8. Environment Variables

**File**: `backend/.env`
```
DATABASE_URL=vertica://username:password@host:port/database
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
FRONTEND_URL=http://localhost:3000
RESET_TOKEN_EXPIRY_MINUTES=15
```

### 9. Dependencies

**File**: `backend/requirements.txt`
```
fastapi
uvicorn
sqlalchemy
python-dotenv
email-validator
vertica-sqlalchemy
vertica-python
```

---

## Data Flow

### Forgot Password Flow:
1. User enters email → Frontend sends POST `/forgot-password`
2. Backend checks if user exists (`get_user_by_email()`)
3. Generate Base64 reset key (`generate_reset_key_base64()`)
4. Get current Unix timestamp
5. Delete expired reset links for user
6. Create entry in `od_idm.oto_idm_password_reset_link` table
7. Send email with reset link (button only, English)
8. Return success response (generic, doesn't reveal if email exists)

### Reset Password Flow:
1. User clicks button in email → Frontend opens `/reset-password?token=...`
2. User enters new password → Frontend sends POST `/reset-password`
3. Backend finds reset link by token (`get_reset_link_by_key()`)
4. Validate token existence and expiration (15 minutes)
5. Get user by `login_uuid` (`get_user_by_id()`)
6. Encode new password in Base64 (`hash_password()`)
7. Update `user_password` and `user_update_time` in `od_idm.oto_idm_user`
8. Create entry in `od_idm.oto_idm_password_reset` table (Base64 password)
9. Create entry in `od_idm.oto_idm_update_audit` table (action = 1)
10. Unlock user account
11. Return success response
12. Frontend redirects to login page

---

## Security Features

- **Base64 Encoding**: Passwords and tokens are Base64 encoded (not encrypted)
- **Secure Token Generation**: Uses `secrets.token_urlsafe(32)` then Base64 encoded
- **Automatic Token Expiration**: 15 minutes (configurable via `RESET_TOKEN_EXPIRY_MINUTES`)
- **Token Uniqueness**: `password_reset_key` has unique constraint
- **Email Format Validation**: Uses `EmailStr` from Pydantic
- **Generic Response**: Always returns success for `/forgot-password` (doesn't reveal if email exists)
- **Automatic Account Unlock**: Account is unlocked when password is reset
- **Expired Link Cleanup**: Old expired links are deleted when creating new ones
- **Unix Timestamps**: All timestamps stored as Unix integers (seconds since epoch)

---

## Database Tables Summary

| Table | Schema | Purpose | Key Fields |
|-------|--------|---------|------------|
| `oto_idm_user` | `od_idm` | User accounts | id (UUID), user_primary_email, user_password (Base64) |
| `oto_idm_password_reset_link` | `od_idm` | Reset tokens | password_reset_key (Base64), password_reset_time (Unix) |
| `oto_idm_password_reset` | `od_idm` | Reset history | password_new_value (Base64), password_reset_time (Unix) |
| `oto_idm_update_audit` | `od_idm` | Audit trail | update_action (1=Reset), update_time (Unix) |
| `oto_idm_activities` | `od_idm` | Login activities | login_state, login_time |

---

## Files Created/Modified

### Created Files:
- `backend/models/password_reset_link.py`
- `backend/models/password_reset.py`
- `backend/models/update_audit.py`
- `backend/schemas/password_reset.py`
- `backend/utils/email.py`
- `backend/utils/token.py`
- `backend/utils/password.py`
- `backend/vertica_connection.py`
- `backend/vertica_helpers.py`
- `backend/create_vertica_tables.py`
- `backend/init_user.py`
- `frontend/src/app/forgot-password/page.tsx`
- `frontend/src/app/reset-password/page.tsx`

### Modified Files:
- `backend/main.py` - Added password reset endpoints using Vertica helpers
- `backend/models/user.py` - Updated to use UUID, Base64 password, schema `od_idm`
- `backend/models/activities.py` - Updated to use UUID and schema `od_idm`
- `backend/requirements.txt` - Added vertica-python, vertica-sqlalchemy
- `backend/database.py` - Updated for Vertica connection

---

## Implementation Notes

### Key Differences from Original Plan:
1. **Database**: Uses Vertica instead of PostgreSQL
2. **Connection**: Direct `vertica-python` instead of SQLAlchemy ORM
3. **Password Storage**: Base64 encoding instead of bcrypt hashing
4. **Schema**: All tables in `od_idm` schema
5. **Timestamps**: Unix timestamps (Integer) instead of DateTime
6. **IDs**: UUID instead of Integer
7. **Email**: English language, button-only (no text link)
8. **Token Expiry**: 15 minutes instead of 24 hours
9. **Reset Links**: Kept in database for historical purposes (not deleted after use)

### Testing:
- Tables created in Vertica schema `od_idm`
- Default users created: `faouadi@confoline.com` / `farouk123`
- Email sending configured via Gmail SMTP
- Frontend pages in English

---

## Frontend Pages

### Forgot Password Page (`/forgot-password`)
- English interface
- Email input field
- "Send Reset Link" button
- Success/error messages in English
- Link to Sign In page

### Reset Password Page (`/reset-password`)
- English interface
- New password and confirm password fields
- "Reset Password" button
- Token validation from URL parameter
- Success/error messages in English
- Auto-redirect to login on success

---

## Email Template

**Subject**: Password Reset Request

**Content** (English):
- Greeting
- Explanation of password reset request
- **Button**: "Reset My Password" (centered, no text link)
- Expiration notice: "This link will expire in 15 minutes"
- Security notice: "If you did not request this password reset, please ignore this email"
- Signature: "The Otodeep Team"

**No text link provided** - only the button is clickable.

---

## Configuration

### Database Connection:
- Format: `vertica://username:password@host:port/database`
- Example: `vertica://od_injection:otoD2026_@ns350592.ip-37-187-152.eu:5433/itomdb`
- Schema: `od_idm`

### SMTP Configuration:
- Host: `smtp.gmail.com`
- Port: `587` (TLS)
- Authentication: Username/Password (App Password for Gmail)

### Token Configuration:
- Expiry: 15 minutes (configurable)
- Format: Base64 encoded secure token
- Storage: `od_idm.oto_idm_password_reset_link.password_reset_key`

---

## Security Considerations

⚠️ **Important**: Base64 encoding is **NOT encryption**. It is easily reversible encoding.

- Passwords stored in Base64 can be decoded by anyone with database access
- Tokens stored in Base64 can be decoded
- **Recommendation for Production**: Consider using bcrypt or another hashing algorithm for passwords

---

## Status

✅ **Completed**
- All database tables created in Vertica schema `od_idm`
- Password reset endpoints implemented
- Email service configured
- Frontend pages created (English)
- Default users created
- All functionality tested and working

---

## Next Steps (Optional Improvements)

1. **Security Enhancement**: Implement bcrypt hashing for passwords instead of Base64
2. **Token Security**: Consider encrypting tokens before Base64 encoding
3. **Rate Limiting**: Add rate limiting for password reset requests
4. **Email Templates**: Create multiple email templates for different scenarios
5. **Audit Logging**: Enhanced logging for security events
