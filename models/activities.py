"""
Schema documentation for oto_idm_activities table
This is a documentation-only model. The actual database operations use vertica_helpers.py
"""
# Schema: od_idm
# Table: oto_idm_activities

class OtoIDMActivities:
    """
    Activities model documentation
    
    Table: od_idm.oto_idm_activities
    Primary Key: id (UUID)
    Foreign Key: login_uuid -> od_idm.oto_idm_user.id
    """
    
    # id: UUID PRIMARY KEY
    # login_uuid: UUID NOT NULL REFERENCES od_idm.oto_idm_user(id)
    # login_time: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    # login_state: VARCHAR NOT NULL (success | failed)
    pass
