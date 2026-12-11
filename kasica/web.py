"""Veb sloj aplikacije Kasica (Flask)."""
import os
from datetime import date

from flask import Flask, flash, g, redirect, render_template, request, session, url_for

from .auth import AuthService
from .db import connect, init_db
from .errors import AuthError


def create_app(db_path="kasica.db", today=date.today):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get("KASICA_SECRET", "dev-secret-change-me"), DB_PATH=db_path)
    setup = connect(db_path)
    init_db(setup)
    setup.close()

    def db():
        if "db" not in g:
            g.db = connect(app.config["DB_PATH"])
        return g.db

    @app.teardown_appcontext
    def close_db(_error):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    @app.route("/")
    def index():
        return redirect(url_for("goals_list"))

    @app.route("/registracija", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            try:
                AuthService(db()).register(request.form.get("name", ""), request.form.get("email", ""),
                                           request.form.get("password", ""))
            except AuthError as error:
                flash(str(error), "error")
            else:
                flash("Nalog je napravljen. Prijavite se.", "ok")
                return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/prijava", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            try:
                user = AuthService(db()).login(request.form.get("email", ""), request.form.get("password", ""))
            except AuthError as error:
                flash(str(error), "error")
            else:
                session["user_id"] = user.id
                session["user_name"] = user.name
                return redirect(url_for("goals_list"))
        return render_template("login.html")

    @app.route("/odjava")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/ciljevi")
    def goals_list():
        if "user_id" not in session:
            return redirect(url_for("login"))
        return render_template("goals.html")

    return app
