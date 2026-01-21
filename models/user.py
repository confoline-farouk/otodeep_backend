"""
Schema documentation for oto_idm_user table
This is a documentation-only model. The actual database operations use vertica_helpers.py
"""
# Schema: od_idm
# Table: oto_idm_user

class OtoIDMUser:
    """
    User model documentation
    
    Table: od_idm.oto_idm_user
    Primary Key: id (UUID)
    """
    
    # id: UUID PRIMARY KEY
    # user_name: VARCHAR(150)
    # user_full_name: VARCHAR(300)
    # user_primary_email: VARCHAR(100) UNIQUE NOT NULL (indexed)
    # user_primary_phone: VARCHAR(100)
    # user_address: VARCHAR(200)
    # user_zipcode: VARCHAR(10)
    # user_city: VARCHAR(50)
    # user_country: VARCHAR(2)
    # user_website: VARCHAR(150)
    # user_password: VARCHAR(1000) NOT NULL (Base64 encoded)
    # user_group: VARCHAR(1000)
    # user_roles: VARCHAR(5000)
    # user_state: VARCHAR(50)
    # user_type: VARCHAR(50)
    # user_is_locked: BOOLEAN DEFAULT FALSE
    # user_create_time: INTEGER (Unix timestamp)
    # user_update_time: INTEGER (Unix timestamp)
    pass
