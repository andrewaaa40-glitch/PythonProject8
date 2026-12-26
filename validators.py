from models import db, User, NewStarterTicket
from onboarding_tasks import onboarding_tasks



# Password validation
def validate_password(password):
    return len(password) >= 12 # Minimum of 12 characters


# Full name only have letters and spaces
def validate_full_name(full_name):
    return all(char.isalpha() or char.isspace() for char in full_name) and bool(full_name.strip())


# Username contains only letters
def validate_username(username):
    return username.isalpha()


# Available username
def is_username_available(username, exclude_ticket_id=None, exclude_user_id=None):

    # Check if the username exists in the registered users table
    user_query = User.query.filter_by(username=username)

    # Exclude its own User ID to stop it flagging as a duplicate
    if exclude_user_id is not None:
        user_query = user_query.filter(User.id != exclude_user_id)

    # Check if username exists in the new-starter tickets table
    ticket_query = NewStarterTicket.query.filter_by(username=username)

    # Exclude its own new-starter ticket ID to stop it flagging as a duplicate
    if exclude_ticket_id is not None:
        ticket_query = ticket_query.filter(NewStarterTicket.id != exclude_ticket_id)

    # Return True if the username is available in both tables, otherwise False
    return user_query.first() is None and ticket_query.first() is None


# Validate that the assigned engineer exists and is not an administrator
def check_agent_id(assigned_agent_id):

    # Validates the submitted ID contains only digits before converting to an integer
    if not assigned_agent_id.isdigit():
        return False

    # Retrieve user from the database using their ID
    user = db.session.get(User, int(assigned_agent_id))

    # Return True if the user exists and is not an admin, otherwise False
    return user is not None and not user.is_admin


# Existing Department validation
def check_department(department):
    return department in onboarding_tasks # Returns True if department exist and False if otherwise
