"""
Fonctions helper pour faciliter les requêtes Vertica
"""
import uuid
from vertica_connection import get_vertica_connection

def dict_fetchone(cursor):
    """Convertir une ligne de résultat en dictionnaire"""
    columns = [desc[0] for desc in cursor.description] if cursor.description else []
    row = cursor.fetchone()
    if row:
        return dict(zip(columns, row))
    return None

def dict_fetchall(cursor):
    """Convertir toutes les lignes de résultat en liste de dictionnaires"""
    columns = [desc[0] for desc in cursor.description] if cursor.description else []
    rows = cursor.fetchall()
    return [dict(zip(columns, row)) for row in rows]

def get_user_by_email(email: str):
    """Récupérer un utilisateur par email"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM od_idm.oto_idm_user WHERE user_primary_email = %s",
            (email,)
        )
        return dict_fetchone(cursor)

def get_user_by_id(user_id: str):
    """Récupérer un utilisateur par ID"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM od_idm.oto_idm_user WHERE id = %s",
            (user_id,)
        )
        return dict_fetchone(cursor)

def update_user_password(user_id: str, new_password: str, update_time: int):
    """Mettre à jour le mot de passe d'un utilisateur"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE od_idm.oto_idm_user 
            SET user_password = %s, user_update_time = %s, user_is_locked = FALSE
            WHERE id = %s
            """,
            (new_password, update_time, user_id)
        )
        conn.commit()

def create_activity(login_uuid: str, login_state: str):
    """Créer une activité de connexion"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO od_idm.oto_idm_activities (id, login_uuid, login_state)
            VALUES (%s, %s, %s)
            """,
            (str(uuid.uuid4()), login_uuid, login_state)
        )
        conn.commit()

def get_last_failed_attempts(login_uuid: str, limit: int = 3):
    """Récupérer les dernières tentatives échouées"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM od_idm.oto_idm_activities 
            WHERE login_uuid = %s AND login_state = 'failed'
            ORDER BY login_time DESC
            LIMIT %s
            """,
            (login_uuid, limit)
        )
        return dict_fetchall(cursor)

def lock_user(user_id: str):
    """Verrouiller un compte utilisateur"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE od_idm.oto_idm_user SET user_is_locked = TRUE WHERE id = %s",
            (user_id,)
        )
        conn.commit()

def get_reset_link_by_key(reset_key: str):
    """Récupérer un lien de reset par sa clé"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM od_idm.oto_idm_password_reset_link WHERE password_reset_key = %s",
            (reset_key,)
        )
        return dict_fetchone(cursor)

def delete_expired_reset_links(login_uuid: str, expiry_time: int):
    """Supprimer les liens de reset expirés"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            DELETE FROM od_idm.oto_idm_password_reset_link 
            WHERE login_uuid = %s AND password_reset_time < %s
            """,
            (login_uuid, expiry_time)
        )
        conn.commit()

def create_reset_link(login_uuid: str, reset_time: int, reset_key: str):
    """Créer un nouveau lien de reset"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO od_idm.oto_idm_password_reset_link (id, login_uuid, password_reset_time, password_reset_key)
            VALUES (%s, %s, %s, %s)
            """,
            (str(uuid.uuid4()), login_uuid, reset_time, reset_key)
        )
        conn.commit()

def delete_reset_link(reset_key: str):
    """Supprimer un lien de reset"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM od_idm.oto_idm_password_reset_link WHERE password_reset_key = %s",
            (reset_key,)
        )
        conn.commit()

def create_password_reset_entry(login_uuid: str, reset_time: int, new_password: str):
    """Créer une entrée dans oto_idm_password_reset"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO od_idm.oto_idm_password_reset (id, login_uuid, password_reset_time, password_new_value)
            VALUES (%s, %s, %s, %s)
            """,
            (str(uuid.uuid4()), login_uuid, reset_time, new_password)
        )
        conn.commit()

def create_update_audit_entry(login_uuid: str, update_action: int, update_time: int):
    """Créer une entrée dans oto_idm_update_audit"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO od_idm.oto_idm_update_audit (id, login_uuid, update_action, update_time)
            VALUES (%s, %s, %s, %s)
            """,
            (str(uuid.uuid4()), login_uuid, update_action, update_time)
        )
        conn.commit()

def create_user(email: str, password: str, create_time: int = None, update_time: int = None):
    """Créer un nouvel utilisateur"""
    import time
    if create_time is None:
        create_time = int(time.time())
    if update_time is None:
        update_time = int(time.time())
    
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        user_id = str(uuid.uuid4())
        cursor.execute(
            """
            INSERT INTO od_idm.oto_idm_user 
            (id, user_primary_email, user_password, user_is_locked, user_create_time, user_update_time)
            VALUES (%s, %s, %s, FALSE, %s, %s)
            """,
            (user_id, email, password, create_time, update_time)
        )
        conn.commit()
        return user_id

# =========================
# Provider functions
# =========================

def get_provider_by_email(email: str):
    """Récupérer un provider par email"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM od_idm.oto_idm_provider WHERE provider_primary_email = %s",
            (email,)
        )
        return dict_fetchone(cursor)

def get_provider_by_id(provider_id: str):
    """Récupérer un provider par ID"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM od_idm.oto_idm_provider WHERE id = %s",
            (provider_id,)
        )
        return dict_fetchone(cursor)

def update_provider_password(provider_id: str, new_password: str, update_time: int):
    """Mettre à jour le mot de passe d'un provider"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE od_idm.oto_idm_provider 
            SET provider_password = %s, provider_update_time = %s, provider_is_locked = FALSE
            WHERE id = %s
            """,
            (new_password, update_time, provider_id)
        )
        conn.commit()

def lock_provider(provider_id: str):
    """Verrouiller un compte provider"""
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE od_idm.oto_idm_provider SET provider_is_locked = TRUE WHERE id = %s",
            (provider_id,)
        )
        conn.commit()

def create_provider(email: str, password: str, create_time: int = None, update_time: int = None):
    """Créer un nouveau provider"""
    import time
    if create_time is None:
        create_time = int(time.time())
    if update_time is None:
        update_time = int(time.time())
    
    with get_vertica_connection() as conn:
        cursor = conn.cursor()
        provider_id = str(uuid.uuid4())
        cursor.execute(
            """
            INSERT INTO od_idm.oto_idm_provider 
            (id, provider_primary_email, provider_password, provider_is_locked, provider_create_time, provider_update_time)
            VALUES (%s, %s, %s, FALSE, %s, %s)
            """,
            (provider_id, email, password, create_time, update_time)
        )
        conn.commit()
        return provider_id
