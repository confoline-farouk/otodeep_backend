"""
Schema documentation for oto_idm_update_audit table
This is a documentation-only model. The actual database operations use vertica_helpers.py
"""
# Schema: od_idm
# Table: oto_idm_update_audit

class OtoIDMUpdateAudit:
    """
    Update audit model documentation
    
    Table: od_idm.oto_idm_update_audit
    Primary Key: id (UUID)
    Foreign Key: login_uuid -> od_idm.oto_idm_user.id
    """
    
    # id: UUID PRIMARY KEY
    # login_uuid: UUID NOT NULL REFERENCES od_idm.oto_idm_user(id) (indexed)
    # update_action: INTEGER NOT NULL (1 = Password Reset, etc.)
    # update_time: INTEGER NOT NULL (Unix timestamp)
    pass
