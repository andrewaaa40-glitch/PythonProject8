from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
db = SQLAlchemy()


#### for IT engineer and HR
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(64))
    username = db.Column(db.String(20), unique=True) #unique ensures 2 users can't have the same username
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)


### Onboarding task templates and db
class OnboardingTask(db.Model): ## this stores the task status
    id = db.Column(db.Integer, primary_key=True)

    ticket_id = db.Column(db.Integer, db.ForeignKey('new_starter_ticket.id'), nullable=False)
    task_name = db.Column(db.String(100), nullable=False)
    completed = db.Column(db.Boolean, nullable=False, default=False)


#### new starter ticket db

class NewStarterTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    starter_full_name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(20), nullable=False, unique=True)
    job_title = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    office_location = db.Column(db.String(100), nullable=False)
    manager_name = db.Column(db.String(100), nullable=False)

    assigned_agent_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    overall_status = db.Column(
        db.String(30),
        nullable=False,
        default='Not Started'
    )

    engineer_notes = db.Column(
        db.Text,
        nullable=False,
        default=''
    )


    created_date = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp()
    )

    onboarding_tasks = db.relationship(
        "OnboardingTask",
        backref="ticket",
        lazy=True,
        cascade="all, delete-orphan" # Deletes tasks if ticket is deleted
    )
