"""
Script pour créer les tables Vertica directement avec vertica-python
"""
import vertica_python
from urllib.parse import urlparse
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
parsed = urlparse(DATABASE_URL)

# Configuration Vertica
vertica_config = {
    'host': parsed.hostname,
    'port': parsed.port or 5433,
    'user': parsed.username,
    'password': parsed.password,
    'database': parsed.path.lstrip('/'),
    'autocommit': False,
    'tlsmode': 'disable'
}

def create_tables():
    """Créer toutes les tables dans le schéma od_idm"""
    conn = vertica_python.connect(**vertica_config)
    cursor = conn.cursor()
    
    try:
        # Créer le schéma s'il n'existe pas
        cursor.execute("CREATE SCHEMA IF NOT EXISTS od_idm")
        
        # Table oto_idm_user
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS od_idm.oto_idm_user (
                id UUID PRIMARY KEY,
                user_name VARCHAR(150),
                user_full_name VARCHAR(300),
                user_primary_email VARCHAR(100) UNIQUE NOT NULL,
                user_primary_phone VARCHAR(100),
                user_address VARCHAR(200),
                user_zipcode VARCHAR(10),
                user_city VARCHAR(50),
                user_country VARCHAR(2),
                user_website VARCHAR(150),
                user_password VARCHAR(1000) NOT NULL,
                user_group VARCHAR(1000),
                user_roles VARCHAR(5000),
                user_state VARCHAR(50),
                user_type VARCHAR(50),
                user_is_locked BOOLEAN DEFAULT FALSE,
                user_create_time INTEGER,
                user_update_time INTEGER
            )
        """)
        
        # Table oto_idm_provider (champs avec préfixe provider_)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS od_idm.oto_idm_provider (
                id UUID PRIMARY KEY,
                provider_name VARCHAR(150),
                provider_full_name VARCHAR(300),
                provider_primary_email VARCHAR(100) UNIQUE NOT NULL,
                provider_primary_phone VARCHAR(100),
                provider_address VARCHAR(200),
                provider_zipcode VARCHAR(10),
                provider_city VARCHAR(50),
                provider_country VARCHAR(2),
                provider_website VARCHAR(150),
                provider_password VARCHAR(1000) NOT NULL,
                provider_group VARCHAR(1000),
                provider_roles VARCHAR(5000),
                provider_state VARCHAR(50),
                provider_type VARCHAR(50),
                provider_is_locked BOOLEAN DEFAULT FALSE,
                provider_create_time INTEGER,
                provider_update_time INTEGER
            )
        """)
        
        # Table oto_idm_activities (utilisée pour users et providers)
        # Pas de contrainte FK stricte car login_uuid peut référencer user ou provider
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS od_idm.oto_idm_activities (
                id UUID PRIMARY KEY,
                login_uuid UUID NOT NULL,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                login_state VARCHAR NOT NULL
            )
        """)
        
        # Table oto_idm_password_reset_link (utilisée pour users et providers)
        # Pas de contrainte FK stricte car login_uuid peut référencer user ou provider
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS od_idm.oto_idm_password_reset_link (
                id UUID PRIMARY KEY,
                login_uuid UUID NOT NULL,
                password_reset_time INTEGER NOT NULL,
                password_reset_key VARCHAR(1000) UNIQUE NOT NULL
            )
        """)
        
        # Table oto_idm_password_reset (utilisée pour users et providers)
        # Pas de contrainte FK stricte car login_uuid peut référencer user ou provider
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS od_idm.oto_idm_password_reset (
                id UUID PRIMARY KEY,
                login_uuid UUID NOT NULL,
                password_reset_time INTEGER NOT NULL,
                password_new_value VARCHAR(1000) NOT NULL
            )
        """)
        
        # Table oto_idm_update_audit (utilisée pour users et providers)
        # Pas de contrainte FK stricte car login_uuid peut référencer user ou provider
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS od_idm.oto_idm_update_audit (
                id UUID PRIMARY KEY,
                login_uuid UUID NOT NULL,
                update_action INTEGER NOT NULL,
                update_time INTEGER NOT NULL
            )
        """)
        
        conn.commit()
        print("OK - Toutes les tables ont ete creees avec succes dans le schema od_idm !")
        
    except Exception as e:
        conn.rollback()
        print(f"ERREUR - Erreur lors de la creation des tables : {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    print("=" * 60)
    print("Creation des tables Vertica")
    print("=" * 60)
    create_tables()
    print("=" * 60)
