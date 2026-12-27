# Standard library imports
import logging
import os
from datetime import datetime, date
from logging.handlers import RotatingFileHandler

# Third-party imports
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash

# Local application imports
from models import db, User, NewStarterTicket, OnboardingTask
from onboarding_tasks import onboarding_tasks
from validators import (validate_password, is_username_available, check_agent_id, check_department,
                        validate_full_name, validate_username)


app = Flask(__name__)


# Application logging
os.makedirs('logs', exist_ok=True) # Makes a log folder
file_handler = RotatingFileHandler('logs/app.log', maxBytes=1000000, backupCount=10) # Saves logging to log file
file_handler.setLevel(logging.WARNING) # Records warnings, errors and critical problems.
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
app.logger.addHandler(file_handler) #Connects the file handler to Flask application.
app.logger.setLevel(logging.WARNING) # Does not save logs that are less severe than a warning



# Connecting to SQL DB
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('TEST_DATABASE_URI','sqlite:///database.db')
db.init_app(app)

# Secret Key
app.secret_key = os.environ.get('SECRET_KEY') # Gets the secret key from an environment variable

if not app.secret_key:
    raise RuntimeError('SECRET_KEY environment variable is not set')
    # Stops application from running if it doesn't have access to the secret key


##Ensuring everyone logs in to use application and checks who logged in
login_manager = LoginManager()
login_manager.login_view = 'login' #redirects users trying to access document without logging in
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))



# Retrieving onboarding tasks
def get_onboarding_tasks(department):
    return onboarding_tasks.get(department, [])


# Login to app
@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        username = request.form['nm'].casefold()
        password = request.form['password']
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            flash('You are now logged in')
            login_user(user)
            return redirect(url_for('home'))


        else:
            app.logger.warning('Failed login attempt') # Logs the failed login attempt
            flash('Password or username is incorrect','failed')

    return render_template('login.html')

# Homepage route
@app.route('/',  methods=['POST', 'GET'])
@login_required
def home():
    return render_template('home.html')


#  Create new engineer or HR
@app.route('/register', methods=['POST', 'GET'])
def register():
    if request.method == 'POST':

        full_name = request.form['full_name'].strip().title()
        if not validate_full_name(full_name):
            app.logger.warning('Invalid full name %s', full_name)
            flash('Full name should only contain letters and a space','failed')
            return redirect(url_for('register'))


        username = request.form['username'].strip().casefold()
        if not validate_username(username):
            app.logger.warning('Invalid username %s', username)
            flash('Username should only contain letters','failed')
            return redirect(url_for('register'))

        ## Create and hash password if it is valid
        password = request.form['password']
        if not validate_password(password):
            flash("Password must contain at least 12 characters", "failed")
            return redirect(url_for('register'))

        password = generate_password_hash(password)

        is_admin = False

        if current_user.is_authenticated and current_user.is_admin: # Allow admins to assign Admin access level
            if request.form.get('access_level') == 'Admin':
                is_admin = True

        new_user = User(
            full_name=full_name,
            username=username,
            password=password,
            is_admin=is_admin
        )

        try:
            if is_username_available(new_user.username): # Runs block if no user or new-starter is using this username

                db.session.add(new_user)
                db.session.commit()
                flash('You are now registered', 'success')

                if current_user.is_authenticated:
                    return redirect(url_for('registered_users'))
                else:
                    return redirect(url_for('login'))

            else:
                app.logger.warning('Registration failed: Username already exists')
                flash('Username is taken', 'warning')
                return redirect(url_for('register'))

        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception('Database error during registration')
            flash('Something went wrong, please try again', 'failed')
            return redirect(url_for('register'))

    return render_template('register.html')


# Update user
@app.route('/registered_users/<int:user_id>', methods=['GET', 'POST'])
@login_required
def update_users(user_id):

    chosen_user = User.query.get_or_404(user_id)

    # Only admins or the account owner can update the account
    if not current_user.is_admin and current_user.id != chosen_user.id:
        app.logger.warning(
            "Unauthorized update attempt for user ID %s", user_id
        )
        flash("You are not authorised to update this user", "failed")
        return redirect(url_for('registered_users'))

    if request.method == 'POST':

        # Get submitted details to update database

        full_name = request.form['full_name'].strip().title()
        if not validate_full_name(full_name): # Check full name does not have numbers
            app.logger.warning('Invalid full name %s', user_id)
            flash('Full name should only contain letters and a space','failed')
            return redirect(url_for('update_users', user_id=user_id))

        new_username = request.form['username'].strip().casefold()
        if not validate_username(new_username): # Check username does not have numbers
            app.logger.warning('Invalid username %s', user_id)
            flash('Username should only contain letters','failed')
            return redirect(url_for('update_users', user_id=user_id))


        # Validate password before updating user
        password = request.form.get('password', '')
        if password and not validate_password(password):
            flash("Password must contain at least 12 characters", "failed")
            return redirect(url_for('update_users', user_id=user_id))

        # Only admins can change access levels
        if current_user.is_admin:
            requested_admin = request.form.get('access_level') == 'Admin'
        else:
            requested_admin = chosen_user.is_admin

        try:
            if new_username != chosen_user.username: # checks username availability only if username is being updated
            # Check username does not already exist in User or NewStarterTicket tables
                if not is_username_available(new_username, exclude_user_id=user_id):
                    app.logger.warning("User ID %s: Username update failed as username already exists",user_id)
                    flash("Username already exists. Please choose another.", "warning")
                    return redirect(url_for('update_users', user_id=user_id))

            # Update user details
            chosen_user.full_name = full_name
            chosen_user.username = new_username

            # Update password
            if password:
                chosen_user.password = generate_password_hash(password)

            # Allow only admins to update access level
            if current_user.is_admin:
                chosen_user.is_admin = requested_admin

            db.session.commit()

            flash("User updated successfully", "success")
            return redirect(url_for('registered_users'))

        except SQLAlchemyError: # Catch SQL errors
            db.session.rollback() # Rollback all changes
            app.logger.exception("Failed to update user ID %s", user_id) # Log error
            flash("Unable to update user", "failed")
            return redirect(url_for('update_users', user_id=user_id))

    return render_template('UpdateUser.html', user=chosen_user)


#Delete registered users
@app.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
def delete_registered_user(user_id):

    # Only admins can delete users
    if not current_user.is_admin:
        app.logger.warning('Unauthorised user deletion attempt: User ID %s, Attempt_del_user ID %s',
                           current_user.id,
                           user_id)  # Logs who attempted to delete a user and the account that was being deleted

        flash('You are not authorised to delete this user', 'failed')
        return redirect(url_for('registered_users'))

    # Find the user being deleted
    chosen_user = User.query.get_or_404(user_id)

    # Checks all assigned tickets to user
    assigned_tickets = NewStarterTicket.query.filter_by(assigned_agent_id=user_id).all()

    # Stop deletion if tickets are assigned
    if assigned_tickets:

        ticket_ids = []
        for ticket in assigned_tickets:
            ticket_ids.append(str(ticket.id))  # Storing a list of ticket IDs assigned inside ticket_ids list

        flash(f'{chosen_user.full_name} cannot be deleted because ticket ID/IDs: {','.join(ticket_ids)},'
            f' are assigned to engineer. Please reassign their tickets first.','failed')
        return redirect(url_for('registered_users'))

    # Delete user if no tickets are assigned
    db.session.delete(chosen_user)
    try:
        db.session.commit()
        flash('User has been deleted successfully', 'success')
        return redirect(url_for('registered_users'))
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Failed to delete user ID %s", user_id)
        flash("Unable to delete user", "failed")
        return redirect(url_for('registered_users'))


# View User Table (Stores HR and IT engineers)
@app.route('/registered_users')
@login_required
def registered_users():
    registered_users = User.query.all()
    return render_template('RegisteredUsers.html', registered_users=registered_users)


# Create New-Starter ticket
@app.route('/NewStarterTicket', methods=['GET', 'POST'])
@login_required
def new_starter_ticket():
    users = User.query.all()
    if request.method == 'POST':

        starter_full_name = request.form['starter_full_name']
        if not validate_full_name(starter_full_name):
            app.logger.warning('Invalid starter full name %s', starter_full_name)
            flash('Starter full name should only contain letters, spaces, hyphens or apostrophes',
                  'failed')
            return redirect(url_for('new_starter_ticket'))


        username = request.form['username'].strip().casefold()
        if not validate_username(username):
            app.logger.warning('Invalid username %s', username)
            flash('Username should only contain letters')
            return redirect(url_for('new_starter_ticket'))



        job_title = request.form['job_title']

        # Check department exists
        department = request.form['department'].strip()

        if not check_department(department):
            app.logger.warning('Invalid department selected when creating ticket: %s',department)
            flash('Please select a valid department', 'failed')
            return redirect(url_for('new_starter_ticket'))

        # Ensuring new-starters have a future-date
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        if start_date < date.today():
            flash('Start date cannot be in the past', 'failed')
            return redirect(url_for('new_starter_ticket'))

        office_location = request.form['office_location']
        manager_name = request.form['manager_name']

        # Existing Engineer validation
        assigned_agent_id = request.form['assigned_agent_id']
        if not check_agent_id(assigned_agent_id): # Returns False if agent does not exist
            app.logger.warning('User not found when creating new starter ticket')
            flash('Please select a valid engineer', 'failed')
            return redirect(url_for('new_starter_ticket'))


        new_ticket = NewStarterTicket(
            starter_full_name=starter_full_name.title(),
            username=username,
            job_title=job_title,
            department=department,
            start_date=start_date,
            office_location=office_location,
            manager_name=manager_name,
            assigned_agent_id=assigned_agent_id,

        )


        try: #attempts to create ticket
            if is_username_available(new_ticket.username):  # Runs block if no user or new-starter is using this username
                db.session.add(new_ticket)  # creating ticket
                db.session.flush() # Used to send ticket to db so it gets an ID. This is needed when assigning tasks to ticket
                task_names = get_onboarding_tasks(department) # Gets task name based on department

                for task_name in task_names:
                    new_task = OnboardingTask(
                    ticket_id = new_ticket.id,
                    task_name = task_name,
                    completed = False)

                    db.session.add(new_task)

                db.session.commit()
                flash(f'New starter ticket for {starter_full_name} has been created successfully ', 'success')
                return redirect(url_for('ticket', ticket_id=new_ticket.id))

            else:
                app.logger.warning(f'New-starter ticket creation failed as username: {username} already exists')
                flash('Username already exists. Please choose another username.', 'warning')
                return redirect(url_for('new_starter_ticket'))

        except SQLAlchemyError: # Catch database errors
            db.session.rollback() # Reverts database changes before it is commited if something goes wrong.
            app.logger.exception('Database error when creating new-starter ticket') # Records a more detailed error log
            flash('There was an error when creating new-starter ticket. Please try again', 'failed')
            return redirect(url_for('new_starter_ticket'))

    return render_template('NewStarterTicket.html', users=users)


# View all tickets
@app.route('/tickets')
@login_required
def ticket_list():
    tickets = NewStarterTicket.query.all()
    return render_template('TicketList.html', tickets=tickets)


# Show inside tickets
@app.route('/tickets/<int:ticket_id>', methods=['GET', 'POST'])
@login_required
def ticket(ticket_id):
    chosen_ticket = NewStarterTicket.query.get_or_404(ticket_id) # Shows ticket with the ticket id clicked on, if not there, shows 404
    assigned_agent = User.query.get(chosen_ticket.assigned_agent_id)
    tasks = chosen_ticket.onboarding_tasks

    #to calculate progress
    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task.completed)

    if total_tasks > 0:
        progress = round((completed_tasks / total_tasks) * 100)
    else:
        progress = 0


    if request.method == 'POST':
        chosen_ticket.engineer_notes = request.form['engineer_notes'].strip()
        try:
            db.session.commit()
            flash('Engineer notes has been updated successfully', 'success')
            return redirect(url_for('ticket', ticket_id=ticket_id))
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception('Database error when updating ticket')
            flash('There was an error when updating ticket. Please try again', 'failed')
            return redirect(url_for('ticket', ticket_id=ticket_id))

    return render_template('TicketDetails.html',
                           ticket=chosen_ticket,
                           assigned_agent=assigned_agent,
                           tasks=tasks, completed_tasks=completed_tasks,
                           total_tasks=total_tasks,
                           progress=progress)


##Route for saving checkbox changes
@app.route('/tickets/<int:ticket_id>/tasks', methods=['POST'])
@login_required
def update_onboarding_tasks(ticket_id):

    chosen_ticket = NewStarterTicket.query.get_or_404(ticket_id)
    selected_task_ids = request.form.getlist('completed_tasks')

    # Update task completion
    for task in chosen_ticket.onboarding_tasks:
        task.completed = str(task.id) in selected_task_ids

    # Calculate new progress
    total_tasks = len(chosen_ticket.onboarding_tasks)

    completed_tasks = sum(
        1 for task in chosen_ticket.onboarding_tasks
        if task.completed
    )

    if total_tasks > 0:
        progress = round(
            (completed_tasks / total_tasks) * 100
        )
    else:
        progress = 0

    # Update ticket preview status
    chosen_ticket.overall_status = f"{progress}%"
    try:
        # Save BOTH checkbox changes and overall status
        db.session.commit()
        flash('Onboarding progress updated successfully','success')
        return redirect(url_for('ticket', ticket_id=ticket_id))
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception('Database error when updating ticket onboarding tasks%s'
                             , ticket_id)
        flash('There was an error when updating ticket onboarding tasks. Please try again', 'failed')
        return redirect(url_for('ticket', ticket_id=ticket_id))


## Updating ticket
@app.route('/tickets/<int:ticket_id>/edit', methods=['GET', 'POST'])
@login_required
def update_ticket(ticket_id):
    chosen_ticket = NewStarterTicket.query.get_or_404(ticket_id)
    users = User.query.all()
    if request.method == 'POST':

        # Username in correct format and is available check
        new_username = request.form['username'].strip().casefold()

        if not validate_username(new_username):
            app.logger.warning('Could not update username as an invalid username was entered %s', ticket_id)
            flash('Username should contain only letters', 'failed')
            return redirect(url_for('update_ticket', ticket_id=ticket_id))

        if not is_username_available(new_username, exclude_ticket_id=ticket_id):
            app.logger.warning('Ticket ID %s: Username update failed as username already exists',ticket_id)
            flash('Username already exists. Please choose another username.', 'warning')
            return redirect(url_for('update_ticket', ticket_id=ticket_id))

        chosen_ticket.username = new_username


        # Validate new-starter full name
        starter_full_name = request.form['starter_full_name'].strip()

        if not validate_full_name(starter_full_name):
            app.logger.warning('Invalid full name entered when updating ticket ID %s',ticket_id)
            flash('Full name contains invalid characters', 'failed')
            return redirect(url_for('update_ticket', ticket_id=ticket_id))

        chosen_ticket.starter_full_name = starter_full_name


        chosen_ticket.job_title = request.form['job_title'].strip()

        # Update onboarding tasks if department changes
        new_department = request.form['department'].strip()

        # Check new department exists
        if not check_department(new_department):
            app.logger.warning('Invalid department selected when creating ticket: %s',new_department)
            flash('Please select a valid department', 'failed')
            return redirect(url_for('update_ticket', ticket_id=ticket_id))

        if chosen_ticket.department != new_department:

            chosen_ticket.onboarding_tasks.clear() # Remove existing onboarding tasks
            task_names = get_onboarding_tasks(new_department) # Get tasks for the new department

            # Create new onboarding tasks
            for task_name in task_names:
                new_task = OnboardingTask(task_name=task_name, completed=False)
                chosen_ticket.onboarding_tasks.append(new_task)

            # Reset progress
            chosen_ticket.overall_status = '0%'

        chosen_ticket.department = new_department


        # Check start date is not a past date
        chosen_ticket.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        if chosen_ticket.start_date < date.today():
            app.logger.warning('Ticket ID %s: Start date is before today',ticket_id)
            flash('Start date cannot be in the past', 'failed')
            return redirect(url_for('update_ticket', ticket_id=ticket_id))

        chosen_ticket.office_location = request.form['office_location'].strip()
        chosen_ticket.manager_name = request.form['manager_name'].strip()

        #Check agent exists
        assigned_agent_id = request.form['assigned_agent_id']

        if not check_agent_id(assigned_agent_id):
            app.logger.warning('Invalid engineer selected when updating ticket')
            flash('Please select a valid engineer', 'failed')
            return redirect(url_for('update_ticket', ticket_id=ticket_id))

        chosen_ticket.assigned_agent_id = int(assigned_agent_id)

        try: # Error handling for unexpected database errors
            db.session.commit()

        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception('Database error updating ticket ID %s',ticket_id)
            flash('An error occurred while updating the ticket.','failed')
            return redirect(url_for('update_ticket', ticket_id=ticket_id))

        flash('Ticket has been updated successfully', 'success')
        return redirect(url_for('ticket', ticket_id=chosen_ticket.id))
    return render_template('UpdateTicket.html', ticket=chosen_ticket, users=users)

## Delete ticket
@app.route('/tickets/<int:ticket_id>/delete', methods=['POST'])
@login_required
def delete_ticket(ticket_id):
    if not current_user.is_admin: # If user is not an admin, they cannot delete a ticket
        app.logger.warning('Unauthorised ticket deletion attempt: User ID %s, Ticket ID %s',
            current_user.id, ticket_id) # Logs who (user ID) attempted to delete a ticket and the ticket ID

        flash('You are not authorised to delete this ticket', 'failed')
        return redirect(url_for('ticket', ticket_id=ticket_id))

    chosen_ticket = NewStarterTicket.query.get_or_404(ticket_id)
    db.session.delete(chosen_ticket)
    try:
        db.session.commit()
        flash('Ticket has been deleted successfully', 'success')
        return redirect(url_for('ticket_list'))
    except Exception:
        db.session.rollback()
        app.logger.exception('Database error deleting ticket ID %s',ticket_id)
        flash('An error occurred while deleting ticket.','failed')
        return redirect(url_for('ticket_list'))


# Logout user
@app.route('/logout')
@login_required
def logout():
    logout_user() # User is no longer authenticated
    session.clear() # Clears session data
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

# Display for any other error that causes the application to fail
@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    app.logger.error('Internal server error: %s',error)
    return render_template('500.html'), 500


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run()