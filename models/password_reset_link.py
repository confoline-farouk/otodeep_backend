"""
Schema documentation for oto_idm_password_reset_link table
This is a documentation-only model. The actual database operations use vertica_helpers.py
"""
# Schema: od_idm
# Table: oto_idm_password_reset_link

class OtoIDMPasswordResetLink:
    """
    Password reset link model documentation
    
    Table: od_idm.oto_idm_password_reset_link
    Primary Key: id (UUID)
    Foreign Key: login_uuid -> od_idm.oto_idm_user.id
    """
    
    # id: UUID PRIMARY KEY
    # login_uuid: UUID NOT NULL REFERENCES od_idm.oto_idm_user(id) (indexed)
    # password_reset_time: INTEGER NOT NULL (Unix timestamp)
    # password_reset_key: VARCHAR(1000) UNIQUE NOT NULL (indexed, Base64 encoded)
    pass
