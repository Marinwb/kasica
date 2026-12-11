"""Veb sloj aplikacije Kasica (Flask)."""
import os
from datetime import date

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

from .auth import AuthService
from .db import connect, init_db
from .errors import AuthError, NotFoundError, ValidationError
from .goals import GoalService
from .planning import future_value

STATUS_LABELS = {"ostvaren": "Ostvaren", "na_putu": "Na putu", "kasni": "Kasni", "istekao": "Istekao"}


def _parse_amount(text):
    try:
        return float(text.strip().replace(" ", "").replace(",", "."))
    except ValueError:
        raise ValidationError("Neispravan iznos")


def _parse_date(text):
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        raise ValidationError("Neispravan datum, koristite oblik GGGG-MM-DD")


def create_app(db_path="kasica.db", today=date.today):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get("KASICA_SECRET", "dev-secret-change-me"), DB_PATH=db_path)
    app.jinja_env.globals["STATUS_LABELS"] = STATUS_LABELS
    setup = connect(db_path)
    init_db(setup)
    setup.close()

    @app.template_filter("rsd")
    def rsd_filter(value):
        text = "{:,.2f}".format(value)
        return text.replace(",", "#").replace(".", ",").replace("#", ".") + " RSD"

    @app.template_filter("pct")
    def pct_filter(value):
        return "{:.1f}".format(value).replace(".", ",") + "%"

    @app.template_filter("datum")
    def date_filter(value):
        return value.strftime("%d.%m.%Y.")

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
        service = GoalService(db(), today=today)
        return render_template("goals.html", goals=service.list_goals(session["user_id"]),
                               summary=service.summary(session["user_id"]))

    @app.route("/ciljevi/novi", methods=["GET", "POST"])
    def goal_new():
        if "user_id" not in session:
            return redirect(url_for("login"))
        if request.method == "POST":
            try:
                GoalService(db(), today=today).create_goal(
                    session["user_id"], request.form.get("name", ""),
                    _parse_amount(request.form.get("target", "")), _parse_date(request.form.get("deadline", "")))
            except ValidationError as error:
                flash(str(error), "error")
            else:
                flash("Cilj je dodat.", "ok")
                return redirect(url_for("goals_list"))
        return render_template("goal_new.html", form=request.form)

    @app.route("/ciljevi/<int:goal_id>")
    def goal_detail(goal_id):
        if "user_id" not in session:
            return redirect(url_for("login"))
        service = GoalService(db(), today=today)
        try:
            goal = service.get_goal(session["user_id"], goal_id)
        except NotFoundError:
            abort(404)
        return render_template("goal_detail.html", goal=goal, history=service.history(session["user_id"], goal_id))

    @app.route("/ciljevi/<int:goal_id>/uplata", methods=["POST"])
    def goal_deposit(goal_id):
        if "user_id" not in session:
            return redirect(url_for("login"))
        try:
            GoalService(db(), today=today).deposit(session["user_id"], goal_id,
                                                   _parse_amount(request.form.get("amount", "")),
                                                   request.form.get("note", ""))
            flash("Uplata je evidentirana.", "ok")
        except ValidationError as error:
            flash(str(error), "error")
        except NotFoundError:
            abort(404)
        return redirect(url_for("goal_detail", goal_id=goal_id))

    @app.route("/ciljevi/<int:goal_id>/povlacenje", methods=["POST"])
    def goal_withdraw(goal_id):
        if "user_id" not in session:
            return redirect(url_for("login"))
        try:
            GoalService(db(), today=today).withdraw(session["user_id"], goal_id,
                                                    _parse_amount(request.form.get("amount", "")),
                                                    request.form.get("note", ""))
            flash("Povlačenje je evidentirano.", "ok")
        except ValidationError as error:
            flash(str(error), "error")
        except NotFoundError:
            abort(404)
        return redirect(url_for("goal_detail", goal_id=goal_id))

    @app.route("/ciljevi/<int:goal_id>/obrisi", methods=["POST"])
    def goal_delete(goal_id):
        if "user_id" not in session:
            return redirect(url_for("login"))
        try:
            GoalService(db(), today=today).delete_goal(session["user_id"], goal_id)
        except NotFoundError:
            abort(404)
        flash("Cilj je obrisan.", "ok")
        return redirect(url_for("goals_list"))

    @app.route("/kalkulator")
    def calculator():
        if "user_id" not in session:
            return redirect(url_for("login"))
        values = {"initial": request.args.get("initial", "0"), "monthly": request.args.get("monthly", "1000"),
                  "rate": request.args.get("rate", "3"), "months": request.args.get("months", "12")}
        result = paid = None
        if "months" in request.args:
            try:
                initial, monthly = _parse_amount(values["initial"]), _parse_amount(values["monthly"])
                result = future_value(initial, monthly, _parse_amount(values["rate"]), int(values["months"]))
                paid = initial + monthly * int(values["months"])
            except (ValidationError, ValueError) as error:
                flash(str(error) if str(error) else "Neispravan unos", "error")
                result = None
        return render_template("calculator.html", values=values, result=result, paid=paid)

    return app
