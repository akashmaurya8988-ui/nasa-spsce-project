from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
import os

# ---------------- APP SETUP ---------------- #

app = Flask(__name__)   # ✅ FIRST create app

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'secret123'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ---------------- MODELS ---------------- #

class Admin(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    password = db.Column(db.String(50))

# ✅ ONLY ONE Student model
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    course = db.Column(db.String(100))

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    date = db.Column(db.String(20))
    status = db.Column(db.String(10))

class Marks(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    subject = db.Column(db.String(50))
    marks = db.Column(db.Integer)

class Notice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(200))

class Holiday(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20))
    name = db.Column(db.String(100))

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    message = db.Column(db.String(300))

class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    subject = db.Column(db.String(100))
    due_date = db.Column(db.String(20))

# ---------------- LOGIN ---------------- #

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = Admin.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()

        if user:
            login_user(user)
            return redirect('/')
        return "Invalid Credentials"

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/login')

# ---------------- DASHBOARD ---------------- #

@app.route('/')
@login_required
def dashboard():
    return render_template('dashboard.html')

# ---------------- STUDENTS ---------------- #

@app.route('/students')
@login_required
def students():
    data = Student.query.all()
    return render_template('profile.html', students=data)

@app.route('/add_student', methods=['POST'])
@login_required
def add_student():
    name = request.form.get('name')
    email = request.form.get('email')
    course = request.form.get('course')

    if not name:
        return "Name is required!"

    student = Student(name=name, email=email, course=course)
    db.session.add(student)
    db.session.commit()

    return redirect('/students')

@app.route('/update_student/<int:id>', methods=['GET', 'POST'])
@login_required
def update_student(id):
    student = Student.query.get_or_404(id)

    if request.method == 'POST':
        student.name = request.form.get('name')
        student.email = request.form.get('email')
        student.course = request.form.get('course')
        db.session.commit()
        return redirect('/students')

    return render_template('update_student.html', student=student)

@app.route('/delete_student/<int:id>')
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    return redirect('/students')

# ---------------- OTHER MODULES ---------------- #

@app.route('/attendance')
@login_required
def attendance():
    data = Attendance.query.all()
    return render_template('attendance.html', data=data)

@app.route('/add_attendance', methods=['POST'])
@login_required
def add_attendance():
    new = Attendance(
        student_id=request.form.get('student_id'),
        date=request.form.get('date'),
        status=request.form.get('status')
    )
    db.session.add(new)
    db.session.commit()
    return redirect('/attendance')

@app.route('/marks')
@login_required
def marks():
    return render_template('marks.html', data=Marks.query.all())

@app.route('/add_marks', methods=['POST'])
@login_required
def add_marks():
    db.session.add(Marks(
        student_id=request.form.get('student_id'),
        subject=request.form.get('subject'),
        marks=request.form.get('marks')
    ))
    db.session.commit()
    return redirect('/marks')

@app.route('/notices')
@login_required
def notices():
    return render_template('notices.html', data=Notice.query.all())

@app.route('/add_notice', methods=['POST'])
@login_required
def add_notice():
    db.session.add(Notice(message=request.form.get('message')))
    db.session.commit()
    return redirect('/notices')

@app.route('/holidays')
@login_required
def holidays():
    return render_template('holidays.html', data=Holiday.query.all())

@app.route('/add_holiday', methods=['POST'])
@login_required
def add_holiday():
    db.session.add(Holiday(
        date=request.form.get('date'),
        name=request.form.get('name')
    ))
    db.session.commit()
    return redirect('/holidays')

@app.route('/feedback')
@login_required
def feedback():
    return render_template('feedback.html', data=Feedback.query.all())

@app.route('/add_feedback', methods=['POST'])
@login_required
def add_feedback():
    db.session.add(Feedback(
        name=request.form.get('name'),
        email=request.form.get('email'),
        message=request.form.get('message')
    ))
    db.session.commit()
    return redirect('/feedback')

@app.route('/delete_feedback/<int:id>')
@login_required
def delete_feedback(id):
    fb = Feedback.query.get_or_404(id)
    db.session.delete(fb)
    db.session.commit()
    return redirect('/feedback')

@app.route('/assignments')
@login_required
def assignments():
    return render_template('assignments.html', data=Assignment.query.all())

@app.route('/add_assignment', methods=['POST'])
@login_required
def add_assignment():
    db.session.add(Assignment(
        title=request.form.get('title'),
        subject=request.form.get('subject'),
        due_date=request.form.get('due_date')
    ))
    db.session.commit()
    return redirect('/assignments')

@app.route('/delete_assignment/<int:id>')
@login_required
def delete_assignment(id):
    a = Assignment.query.get_or_404(id)
    db.session.delete(a)
    db.session.commit()
    return redirect('/assignments')

# ---------------- MAIN ---------------- #

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        if not Admin.query.filter_by(username="admin").first():
            db.session.add(Admin(username="admin", password="admin123"))
            db.session.commit()

    app.run(debug=True)