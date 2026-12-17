from app import User
from werkzeug.security import check_password_hash

def test_register_user(client):
                                # Simulates submitting the registration form using the sample data
    response = client.post('/register',
        data={
            'full_name': 'Test User',
            'username': 'testu',
            'password': 'TestPassword123',
            'access_level': 'Standard'
        },
        follow_redirects=True
    )
    print("Status:", response.status_code)
    print("Final URL:", response.request.path) #Shows the last redirect url

    user = User.query.filter_by(username='testu').first()  #Searches for the registered username

    assert user is not None # If True, test user was added to db
    assert user.full_name == 'Test User'
    assert check_password_hash(user.password, 'TestPassword123') is True #checks password matches hashed password
    assert user.is_admin is False #checks test user is not an admin

    print(f"User's full name saved as: {user.full_name}\n"
        f"{user.full_name} admin status: {user.is_admin}\n"
        f"Password hash verified: {check_password_hash(user.password, 'TestPassword123')}\n"
        f"Username saved as: {user.username}"
        )