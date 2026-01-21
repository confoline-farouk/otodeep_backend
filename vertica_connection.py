"""
Module pour gérer les connexions Vertica directement avec vertica-python
"""
import vertica_python
from urllib.parse import urlparse
import os
from dotenv import load_dotenv
from contextlib import contextmanager

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
parsed = urlparse(DATABASE_URL)

# Configuration Vertica
VERTICA_CONFIG = {
    'host': parsed.hostname,
    'port': parsed.port or 5433,
    'user': parsed.username,
    'password': parsed.password,
    'database': parsed.path.lstrip('/'),
    'autocommit': False,
    'tlsmode': 'disable'
}

@contextmanager
def get_vertica_connection():
    """Context manager pour obtenir une connexion Vertica"""
    conn = None
    try:
        conn = vertica_python.connect(**VERTICA_CONFIG)
        yield conn
        # Commit seulement si une transaction est en cours
        try:
            conn.commit()
        except Exception:
            # Si pas de transaction, ignorer l'erreur
            pass
    except Exception:
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        raise
    finally:
        if conn:
            conn.close()
