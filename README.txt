NEW-STARTER IT ONBOARDING TRACKER
================================

1. ABOUT THE APPLICATION
The New-Starter IT Onboarding Tracker is a Python Flask web application for recording and monitoring IT onboarding requests.
Users can create and assign new-starter tickets to IT engineers, work through department-specific checklists,
 save engineer notes and monitor completion progress. Administrators can also delete tickets and manage user access.
 For security, the first admin is created by the seed script, then admins create further admins.

2. LIVE APPLICATION AND SOURCE CODE
Hosted application (Render):
https://pythonproject8-ohh0.onrender.com/

GitHub repository:
https://github.com/andrewaaa40-glitch/PythonProject8

Paste this URL - https://pythonproject8-ohh0.onrender.com/ on web a browser and log in using the demonstration
 account details shown below:

Regular account
•	Username: AndrewA
•	Password: Passwords123

Admin account
•	Username: TomD
•	Password: Administrator1


3. TECHNOLOGIES AND DEPENDENCIES
- Python and Flask: web application and routes
- Flask-Login: authentication and sessions
- Flask-SQLAlchemy / SQLAlchemy: database models and access
- SQLite: application database
- Jinja2, HTML, CSS and Bootstrap: user interface
- Werkzeug: password hashing
- pytest: automated testing
- Gunicorn: production web server on Render

The complete Python package list is in requirements.txt.

4. PROJECT FILES
- app.py: Flask routes, application setup and main logic
- models.py: user, new-starter ticket and onboarding-task database models
- onboarding_tasks.py: department-specific onboarding checklists
- validators.py: password, username, department and engineer validation
- templates/: HTML pages
- static/: CSS
- requirements.txt: Python dependencies
- app.log - logs
- Testing/: automated tests

5. RUNNING THE APPLICATION LOCALLY
Requirements: Python 3.12 or later and pip.

1. Download or clone the repository and open a terminal in the project folder.
2. Create and activate a virtual environment:
   Windows: py -m venv .venv
            .venv\Scripts\activate
   macOS/Linux: python3 -m venv .venv
                source .venv/bin/activate
3. Install dependencies:
   pip install -r requirements.txt
4. Set a unique SECRET_KEY environment variable before starting the app:
   Windows PowerShell: $env:SECRET_KEY = "replace-with-a-long-random-secret"
   macOS/Linux: export SECRET_KEY="replace-with-a-long-random-secret"
5. Start the application:
   python app.py
6. Open http://127.0.0.1:5000 in your browser.

The application uses a local SQLite database (sqlite:///database.db by default) and creates its tables on startup.

6. KEY FEATURES
- Register and sign in to user accounts.
- Create, view and edit new-starter tickets and assign an IT engineer.
- Automatically generate checklists based on the selected department.
- Tick off tasks and save onboarding progress as a percentage.
- Add or update engineer notes.
- Administrators can delete tickets and manage users; standard users have restricted permissions.
- Log out when finished.

7. TESTING
Run automated tests from the Testing folder with pytest or use python -m pytest

8. DEPLOYMENT NOTES
The application is hosted on Render. The SECRET_KEY must be configured as an environment variable in the hosting environment. As this project uses a free Render account, database changes on a hosted instance may be lost after 15
minutes of inactivity.
However, this does not happen if the application is ran locally.