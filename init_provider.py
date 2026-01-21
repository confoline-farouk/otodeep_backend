"""
Script pour créer des providers de test dans la base de données
"""
from vertica_helpers import get_provider_by_email, create_provider
from utils.password import hash_password
import time


def init_default_provider():
    """
    Create default providers if they don't exist.
    Does NOT modify existing provider passwords.
    Utilise vertica-python directement.
    """
    try:
        # Create provider: faouadi@confoline.com
        provider1 = get_provider_by_email("faouadi@confoline.com")
        if provider1:
            print("Provider faouadi@confoline.com already exists")
        else:
            hashed_password1 = hash_password("farouk123")
            current_time = int(time.time())
            create_provider(
                email="faouadi@confoline.com",
                password=hashed_password1,
                create_time=current_time,
                update_time=current_time
            )
            print("Provider created: faouadi@confoline.com / farouk123")
        
        # Create provider: provider@test.com (for testing)
        provider2 = get_provider_by_email("provider@test.com")
        if provider2:
            print("Provider provider@test.com already exists")
        else:
            hashed_password2 = hash_password("provider123")
            current_time = int(time.time())
            create_provider(
                email="provider@test.com",
                password=hashed_password2,
                create_time=current_time,
                update_time=current_time
            )
            print("Provider created: provider@test.com / provider123")
        
        # Create provider: test@provider.com (for testing)
        provider3 = get_provider_by_email("test@provider.com")
        if provider3:
            print("Provider test@provider.com already exists")
        else:
            hashed_password3 = hash_password("test123")
            current_time = int(time.time())
            create_provider(
                email="test@provider.com",
                password=hashed_password3,
                create_time=current_time,
                update_time=current_time
            )
            print("Provider created: test@provider.com / test123")
        
        # Create provider: omegdich@confoline.com
        provider4 = get_provider_by_email("omegdich@confoline.com")
        if provider4:
            print("Provider omegdich@confoline.com already exists")
        else:
            hashed_password4 = hash_password("admin123")
            current_time = int(time.time())
            create_provider(
                email="omegdich@confoline.com",
                password=hashed_password4,
                create_time=current_time,
                update_time=current_time
            )
            print("Provider created: omegdich@confoline.com / admin123")
        
        print("Default providers initialization completed")
        
    except Exception as e:
        print(f"Error initializing providers: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    print("=" * 60)
    print("Initialisation des providers par défaut")
    print("=" * 60)
    init_default_provider()
    print("=" * 60)
