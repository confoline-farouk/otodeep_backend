"""
Schema documentation for oto_idm_password_reset table
This is a documentation-only model. The actual database operations use vertica_helpers.py
"""
# Schema: od_idm
# Table: oto_idm_password_reset

class OtoIDMPasswordReset:
    """
    Password reset history model documentation
    
    Table: od_idm.oto_idm_password_reset
    Primary Key: id (UUID)
    Foreign Key: login_uuid -> od_idm.oto_idm_user.id
    """
    
    # id: UUID PRIMARY KEY
    # login_uuid: UUID NOT NULL REFERENCES od_idm.oto_idm_user(id) (indexed)
    # password_reset_time: INTEGER NOT NULL (Unix timestamp)
    # password_new_value: VARCHAR(1000) NOT NULL (Base64 encoded)
    pass
