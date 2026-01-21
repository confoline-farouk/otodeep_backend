from vertica_helpers import get_user_by_email, create_user
from utils.password import hash_password
import time


def init_default_user():
    """
    Create default users if they don't exist.
    Does NOT modify existing user passwords.
    Utilise vertica-python directement.
    """
    try:
        # Create user: faouadi@confoline.com
        user1 = get_user_by_email("faouadi@confoline.com")
        if user1:
            print("User faouadi@confoline.com already exists")
        else:
            hashed_password1 = hash_password("farouk123")
            current_time = int(time.time())
            create_user(
                email="faouadi@confoline.com",
                password=hashed_password1,
                create_time=current_time,
                update_time=current_time
            )
            print("User created: faouadi@confoline.com / farouk123")
        
        # Create user: user@test.com (for testing)
        user2 = get_user_by_email("user@test.com")
        if user2:
            print("User user@test.com already exists")
        else:
            hashed_password2 = hash_password("123456")
            current_time = int(time.time())
            create_user(
                email="user@test.com",
                password=hashed_password2,
                create_time=current_time,
                update_time=current_time
            )
            print("User created: user@test.com / 123456")
        
        # Create user: omegdich@confoline.com
        user3 = get_user_by_email("omegdich@confoline.com")
        if user3:
            print("User omegdich@confoline.com already exists")
        else:
            hashed_password3 = hash_password("admin123")
            current_time = int(time.time())
            create_user(
                email="omegdich@confoline.com",
                password=hashed_password3,
                create_time=current_time,
                update_time=current_time
            )
            print("User created: omegdich@confoline.com / admin123")
        
        print("Default users initialization completed")
        
    except Exception as e:
        print(f"Error initializing users: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    print("=" * 60)
    print("Initialisation des users par défaut")
    print("=" * 60)
    init_default_user()
    print("=" * 60)
