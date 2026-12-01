import flask
from flask import Flask, redirect, url_for, render_template, request, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import timedelta, datetime
from flask_login import LoginManager, UserMixin, login_required, logout_user, current_user, login_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Connecting to SQL DB
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
app.secret_key = 'hello'
#app.permanent_session_lifetime = timedelta(days=5)

#### for IT engineer and HR
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(64))
    username = db.Column(db.String(20), unique=True) #unique ensures 2 users can't have the same username
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

##Ensuring everyone logs in to use application and checks who is logged in
login_manager = LoginManager()
login_manager.login_view = 'login' #redirects users trying to access document without logging in
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


##Login to app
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
            flash('Password or username is incorrect', 'failed')

    return render_template('login.html')


@app.route('/',  methods=['POST', 'GET'])
@login_required
def home():
    return render_template('home.html')



#  Create new engineer oh HR
@app.route('/register', methods=['POST', 'GET'])
def register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        username = request.form['username'].casefold()
        password = generate_password_hash(request.form['password'])

        if request.form['access_level'] == 'Admin':
            is_admin = True
        else:
            is_admin = False

        new_user = User(
            full_name=full_name,
            username=username,
            password=password,
            is_admin=is_admin
        )

        if User.query.filter_by(username=username).first() is None:
            db.session.add(new_user)
            db.session.commit()
            flash('You are now registered', 'success')
            return redirect(url_for('login'))

        else:
            flash('Username is taken', 'warning')
        return redirect(url_for('register'))
    return render_template('register.html')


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
## Webpage for new starter ticket entry
@app.route('/NewStarterTicket', methods=['GET', 'POST'])
def new_starter_ticket():
    users = User.query.all()
    if request.method == 'POST':
        starter_full_name = request.form['starter_full_name'].title()
        username = request.form['username'].casefold()
        job_title = request.form['job_title']
        department = request.form['department']
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        office_location = request.form['office_location']
        manager_name = request.form['manager_name']
        assigned_agent_id = request.form['assigned_agent_id']
        #overall_status = request.form['overall_status']
        #created_date = request.form['created_date']

        new_ticket = NewStarterTicket(
            starter_full_name=starter_full_name,
            username=username,
            job_title=job_title,
            department=department,
            start_date=start_date,
            office_location=office_location,
            manager_name=manager_name,
            assigned_agent_id=assigned_agent_id,
            #overall_status=overall_status,
            #created_date=created_date
        )
        if NewStarterTicket.query.filter_by(username=username).first() is None:
            db.session.add(new_ticket)
            db.session.commit()
            flash(f'New starter ticket for {starter_full_name} has been created successfully ', 'success')
            return redirect(url_for('home'))
        else:
            flash(f'{starter_full_name} has already been created ', 'information')
    return render_template('NewStarterTicket.html', users=users)

###

## Page to show all tickets

@app.route('/tickets')
def ticket_list():
    tickets = NewStarterTicket.query.all()
    return render_template('TicketList.html', tickets=tickets)

### showing inside tickets (ticket details)

@app.route('/tickets/<int:ticket_id>', methods=['GET', 'POST'])
def ticket(ticket_id):
    chosen_ticket = NewStarterTicket.query.get_or_404(ticket_id) # Shows ticket with the ticket id clicked on, if not there, shows 404
    assigned_agent = User.query.get(chosen_ticket.assigned_agent_id)

    if request.method == 'POST':
        chosen_ticket.engineer_notes = request.form['engineer_notes'].strip()
        db.session.commit()
        flash('Engineer notes has been updated successfully', 'success')
        return redirect(url_for('ticket', ticket_id=ticket_id))
    return render_template('TicketDetails.html', ticket=chosen_ticket, assigned_agent=assigned_agent)

## Updating ticket
@app.route('/tickets/<int:ticket_id>/edit', methods=['GET', 'POST'])
def update_ticket(ticket_id):
    chosen_ticket = NewStarterTicket.query.get_or_404(ticket_id)
    users = User.query.all()
    if request.method == 'POST':
        chosen_ticket.starter_full_name = request.form['starter_full_name'].title().strip()
        chosen_ticket.job_title = request.form['job_title'].strip()
        chosen_ticket.department = request.form['department'].strip()
        chosen_ticket.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        chosen_ticket.office_location = request.form['office_location'].strip()
        chosen_ticket.manager_name = request.form['manager_name'].strip()
        chosen_ticket.assigned_agent_id = request.form['assigned_agent_id'].strip()

        db.session.commit()
        flash('Ticket has been updated successfully', 'success')
        return redirect(url_for('ticket', ticket_id=chosen_ticket.id))
    return render_template('UpdateTicket.html', ticket=chosen_ticket, users=users)

## Delete ticket
@app.route('/tickets/<int:ticket_id>/delete', methods=['POST'])
def delete_ticket(ticket_id):
    chosen_ticket = new_starter_ticket.query.get_or_404(ticket_id)
    db.session.delete(chosen_ticket)
    db.session.commit()
    flash('Ticket has been deleted successfully', 'success')
    return redirect(url_for('ticket_list'))






@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))






with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)

