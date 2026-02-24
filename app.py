
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-this"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(20))
    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)
    password_hash = db.Column(db.String(200))

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100))
    doctor_name = db.Column(db.String(100))
    date_time = db.Column(db.String(50))
    status = db.Column(db.String(50), default="Scheduled")

class MedicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100))
    notes = db.Column(db.Text)
    created_at = db.Column(db.String(50))

class Prescription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100))
    doctor_name = db.Column(db.String(100))
    medicines = db.Column(db.Text)
    created_at = db.Column(db.String(50))

class Insurance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100))
    provider = db.Column(db.String(100))
    policy_number = db.Column(db.String(100))

def current_user():
    if "user_id" in session:
        return User.query.get(session["user_id"])
    return None

@app.route("/")
def index():
    return render_template("index.html", user=current_user())

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        u = User(
            name=request.form["name"],
            email=request.form["email"],
            role=request.form["role"],
            password_hash=generate_password_hash(request.form["password"])
        )
        db.session.add(u)
        db.session.commit()
        flash("Registered successfully. Please login.")
        return redirect(url_for("login"))
    return render_template("register.html", user=current_user())

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = User.query.filter_by(email=request.form["email"]).first()
        if u and check_password_hash(u.password_hash, request.form["password"]):
            session["user_id"] = u.id
            return redirect(url_for("dashboard"))
        flash("Invalid credentials")
    return render_template("login.html", user=current_user())

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    return render_template(
        "dashboard.html",
        user=user,
        appointments=Appointment.query.all(),
        records=MedicalRecord.query.all(),
        prescriptions=Prescription.query.all(),
        insurances=Insurance.query.all()
    )

@app.route("/appointments", methods=["POST"])
def add_appointment():
    ap = Appointment(
        patient_name=request.form["patient"],
        doctor_name=request.form["doctor"],
        date_time=request.form["datetime"]
    )
    db.session.add(ap)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/records", methods=["POST"])
def add_record():
    rec = MedicalRecord(
        patient_name=request.form["patient"],
        notes=request.form["notes"],
        created_at=str(datetime.now())
    )
    db.session.add(rec)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/prescriptions", methods=["POST"])
def add_prescription():
    pr = Prescription(
        patient_name=request.form["patient"],
        doctor_name=request.form["doctor"],
        medicines=request.form["medicines"],
        created_at=str(datetime.now())
    )
    db.session.add(pr)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/insurance", methods=["POST"])
def add_insurance():
    ins = Insurance(
        patient_name=request.form["patient"],
        provider=request.form["provider"],
        policy_number=request.form["policy"]
    )
    db.session.add(ins)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/telemedicine")
def telemedicine():
    return render_template("telemedicine.html", user=current_user(), meeting_link="https://meet.example.com/demo-room")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
