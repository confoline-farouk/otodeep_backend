"""
Schema documentation for oto_idm_provider table
This is a documentation-only model. The actual database operations use vertica_helpers.py
"""
# Schema: od_idm
# Table: oto_idm_provider

class OtoIDMProvider:
    """
    Provider model documentation
    
    Table: od_idm.oto_idm_provider
    Primary Key: id (UUID)
    """
    
    # id: UUID PRIMARY KEY
    # provider_name: VARCHAR(150)
    # provider_full_name: VARCHAR(300)
    # provider_primary_email: VARCHAR(100) UNIQUE NOT NULL (indexed)
    # provider_primary_phone: VARCHAR(100)
    # provider_address: VARCHAR(200)
    # provider_zipcode: VARCHAR(10)
    # provider_city: VARCHAR(50)
    # provider_country: VARCHAR(2)
    # provider_website: VARCHAR(150)
    # provider_password: VARCHAR(1000) NOT NULL (Base64 encoded)
    # provider_group: VARCHAR(1000)
    # provider_roles: VARCHAR(5000)
    # provider_state: VARCHAR(50)
    # provider_type: VARCHAR(50)
    # provider_is_locked: BOOLEAN DEFAULT FALSE
    # provider_create_time: INTEGER (Unix timestamp)
    # provider_update_time: INTEGER (Unix timestamp)
    pass
