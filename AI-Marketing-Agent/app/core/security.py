# Placeholder for security functions
# For demo purposes, authentication is simplified


class User:
    """Mock user class for demo."""
    def __init__(self, id=1, email="demo@example.com"):
        self.id = id
        self.email = email


def get_current_user():
    """Return mock user for demo."""
    return User()
