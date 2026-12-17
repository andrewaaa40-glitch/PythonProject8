NEW-STARTER IT ONBOARDING TRACKER
README - Installation and Running Instructions

1. APPLICATION OVERVIEW
The New-Starter IT Onboarding Tracker is a Flask web application developed to support the management of IT onboarding for new starters.
It allows authorised users to manage new-starter tickets, assign agents, track onboarding tasks and monitor progress.

2. TECHNOLOGIES USED
    - Python
    - Flask and Jinja2
    - Flask-SQLAlchemy and SQLite
    - Flask-Login
    - HTML, CSS and Bootstrap
    - pytest (for automated testing)

3. PREREQUISITES
    - Python 3 installed on the computer
    - Access to a terminal or command prompt
    - The complete application project folder

4. INSTALLATION
    A. Extract the submitted project ZIP file.
    B. Open a terminal or command prompt in the project folder containing app.py.
    C. Create a virtual environment:
       Windows: py -m venv .venv
       macOS/Linux: python3 -m venv .venv
    D. Activate the virtual environment:
       Windows (Command Prompt): .venv\Scripts\activate.bat
       Windows (PowerShell): .venv\Scripts\Activate.ps1
       macOS/Linux: source .venv/bin/activate
    E. Install the project's dependencies:
       pip install -r requirements.txt
       If requirements.txt has not been supplied, create it from the working development environment before submission using:
        pip freeze > requirements.txt

5. DATABASE SETUP
The New-Starter IT Onboarding Tracker uses SQLite as its
database, managed through Flask-SQLAlchemy.

The application contains three database tables:

    1. User
       Stores registered IT Engineer and HR accounts,
       including usernames, hashed passwords and
       administrator permissions.

    2. NewStarterTicket
       Stores new-starter information, including names,
       departments, job titles, start dates, assigned
       agents, ticket statuses and engineer notes.

    3. OnboardingTask
       Stores onboarding tasks associated with each
       new-starter ticket, including task names and
       completion statuses.

DATABASE INITIALISATION

The database tables are automatically created when
the application starts using the following code
in app.py:

    with app.app_context():
        db.create_all()

No separate SQL scripts are required to create
the database tables.

DATABASE RELATIONSHIPS

Each new-starter ticket can contain multiple
onboarding tasks.

Each onboarding task is linked to a new-starter
ticket using the ticket_id as the foreign key.

Each ticket is also linked to an assigned user
using the assigned_agent_id as the foreign key.

Deleting a ticket also deletes its associated
onboarding tasks through a cascade script relationship.

TEST DATABASE

Automated tests use a separate temporary SQLite
database to prevent changes to the main application
database.

The test database is configured in conftest.py
using:

    os.environ["TEST_DATABASE_URI"] = "sqlite://"

Before each test, the required database tables
are created using:

    db.create_all()

After each test, the test database tables are
removed using:

    db.drop_all()


6. RUNNING THE APPLICATION
From the project folder, with the virtual environment active, run:
   python app.py
If your environment uses the Python launcher, use:
   py app.py

If app.py is not configured to start the Flask development server directly, use:
   flask --app app run

Open the local address printed in the terminal (commonly http://127.0.0.1:5000/) in a web browser.

7. USING THE APPLICATION
    - Log in with an authorised account.
    - Create and manage new-starter tickets according to your account permissions.
    - Assign eligible non-admin users to tickets, where supported.
    - Update onboarding tasks and review progress indicators.
    - Administrator-only functions are restricted by the application's access controls.

ACCOUNT SETUP
Users can access the application using the test accounts
provided in Table 5 (Sample Data for Testing) of the
accompanying assignment report.

Alternatively, users can create a new account by
selecting the Register option on the login page.

During registration, users must provide their full name,
username, password and access level.

Once registered, users can log in using their
chosen credentials.

The application supports standard and administrator
accounts, with access to functionality determined
by the assigned permissions.


8. TESTING
If the automated test suite and pytest are included, run the tests from the project folder using:
   python -m pytest
Tests should use the isolated test database configured by the test fixtures, not the live application database.

9. TROUBLESHOOTING
- ModuleNotFoundError: Check that the virtual environment is active and dependencies are installed.
- Database errors: Check the configured SQLite path and whether the required tables exist.
- Port already in use: Stop the other local Flask process or run the application on another port.
- Login problems: Confirm that a suitable test account exists and that the correct credentials are being used.

10. SUBMISSION NOTES
Include this README.txt in the root of the submitted project folder, alongside app.py (or the application's actual entry-point file).
Also include the templates, static assets, required dependency information and any database setup resources needed to run the application.


tetsss