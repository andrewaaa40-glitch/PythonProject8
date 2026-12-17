def test_invalid_login(client): #test login details

    response = client.post('/login',
        data={
            'nm': 'unknownp',
            'password': 'wrongpassword123'
        },
        follow_redirects=True
    )

    assert response.status_code == 200 # checks the final page loaded correctly

    with client.session_transaction() as session:
        assert '_user_id' not in session # checks that no session was created (user did not log in)