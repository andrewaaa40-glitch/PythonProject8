from app import app

##Testing that the application routes to the login page when chosen

def test_login_page():
    app.config['TESTING'] = True  # configuring Flask for testing
    client = app.test_client() # imitates requests to onboarding tracker application without opening a browser
    response = client.get('/login') # imitating visiting the login page
    assert response.status_code == 200
    print(f"URL: {response.request.path}\n"f"Status: {response.status}") #shows the login and HTTP status code
