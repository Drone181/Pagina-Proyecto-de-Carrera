import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer, SignatureExpired

app = Flask(__name__)
app.secret_key = "super_secureSecret_key"

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'kaarla.mtz0123@gmail.com'
app.config['MAIL_PASSWORD'] = 'hlcz qcub tpxu pbcu'

mail = Mail(app)


def get_db():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn

s = URLSafeTimedSerializer(app.secret_key)

@app.route("/")
def index():
    if "user" in session:
        return render_template("home.html", user=session["user"])
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            flash("Usuario o contraseña incorrectos")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", 
                        (username, email, password))
            conn.commit()
            flash("Su cuenta ha sido creada.")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Ese usuario o correo ya existe.")
        finally:
            conn.close()
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login")) 

    username = session["user"]
    return render_template("home.html", user=username)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        email = request.form.get("email")

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()

        if user:
            token = s.dumps(email, salt='password-reset-salt')
            reset_url = url_for('reset_password', token=token, _external=True)

            msg = Message(
                subject="Recuperación de contraseña",
                sender=app.config['MAIL_USERNAME'],
                recipients=[email],
                body=f"Para restablecer tu contraseña, haz clic en el enlace.\n\n{reset_url}\n\nEste enlace solo es valido por una hora."
            )
            mail.send(msg)
            flash("Se ha enviado un enlace para cambiar la contraseña a tu correo.")
            return redirect(url_for("forgot"))
        else:
            flash("Correo no registrado.", "error")
    return render_template("forgot.html")

@app.route("/reset_password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        email = s.loads(token, salt='password-reset-salt', max_age=3600)
    except SignatureExpired:
        flash("El enlace ha expirado.", "error")
        return redirect(url_for('forgot'))
    except:
        flash("El enlace no es valido o ha sido utilizado.", "error")
        return redirect(url_for('forgot'))

    if request.method == "POST":
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]
        
        if new_password != confirm_password:
            flash("Las contraseñas no coinciden.", "error")
            return render_template("reset_password.html", token=token)
        
        conn = get_db()
        cur = conn.cursor()
        cur.execute("UPDATE users SET password=? WHERE email=?", (new_password, email))
        conn.commit()
        conn.close()

        flash("Contraseña cambiada exitosamente.", "success")
        return redirect(url_for("login"))

    return render_template("reset_password.html", token=token)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
