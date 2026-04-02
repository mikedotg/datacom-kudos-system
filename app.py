#!/usr/bin/env python3
"""
Kudos System — Datacom Internal Employee Portal
A feature for employees to publicly recognise and appreciate colleagues.
"""

import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from markupsafe import escape

# Configuration
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///kudos.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ---------- Models ----------

class User(db.Model):
    """Employee user model."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

    kudos_sent = db.relationship("Kudos", foreign_keys="Kudos.sender_id", backref="sender", lazy=True)
    kudos_received = db.relationship("Kudos", foreign_keys="Kudos.recipient_id", backref="recipient", lazy=True)

    def __repr__(self):
        return f"<User {self.name}>"


class Kudos(db.Model):
    """Kudos message model."""
    __tablename__ = "kudos"

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    message = db.Column(db.String(280), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    is_visible = db.Column(db.Boolean, nullable=False, default=True)

    def __repr__(self):
        return f"<Kudos {self.id}: {self.sender_id} → {self.recipient_id}>"


# ---------- Routes ----------

@app.route("/")
def dashboard():
    """Main dashboard — public kudos feed (only visible kudos)."""
    kudos_list = (
        Kudos.query
        .filter_by(is_visible=True)
        .order_by(Kudos.created_at.desc())
        .limit(50)
        .all()
    )
    return render_template("dashboard.html", kudos_list=kudos_list)


@app.route("/give", methods=["GET", "POST"])
def give_kudos():
    """Form to submit new kudos."""
    users = User.query.order_by(User.name).all()

    if request.method == "POST":
        sender_id = request.form.get("sender_id", type=int)
        recipient_id = request.form.get("recipient_id", type=int)
        message = request.form.get("message", "").strip()

        # Validation
        if not sender_id or not recipient_id or not message:
            flash("All fields are required.", "error")
            return render_template("give_kudos.html", users=users)

        if sender_id == recipient_id:
            flash("You cannot give kudos to yourself.", "error")
            return render_template("give_kudos.html", users=users)

        if len(message) > 280:
            flash("Message must be 280 characters or fewer.", "error")
            return render_template("give_kudos.html", users=users)

        # Verify both users exist
        sender = User.query.get(sender_id)
        recipient = User.query.get(recipient_id)
        if not sender or not recipient:
            flash("Invalid user selection.", "error")
            return render_template("give_kudos.html", users=users)

        # Create kudos
        new_kudos = Kudos(
            sender_id=sender_id,
            recipient_id=recipient_id,
            message=escape(message),
        )
        db.session.add(new_kudos)
        db.session.commit()

        flash(f"Kudos sent to {recipient.name}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("give_kudos.html", users=users)


@app.route("/admin")
def admin_panel():
    """Admin panel — view all kudos with moderation controls."""
    kudos_list = Kudos.query.order_by(Kudos.created_at.desc()).all()
    return render_template("admin.html", kudos_list=kudos_list)


@app.route("/admin/hide/<int:kudos_id>", methods=["POST"])
def toggle_visibility(kudos_id):
    """Toggle visibility of a kudos entry (hide/unhide)."""
    kudos = Kudos.query.get_or_404(kudos_id)
    kudos.is_visible = not kudos.is_visible
    db.session.commit()

    status = "visible" if kudos.is_visible else "hidden"
    flash(f"Kudos #{kudos_id} is now {status}.", "success")
    return redirect(url_for("admin_panel"))


@app.route("/admin/delete/<int:kudos_id>", methods=["POST"])
def delete_kudos(kudos_id):
    """Permanently delete a kudos entry."""
    kudos = Kudos.query.get_or_404(kudos_id)
    db.session.delete(kudos)
    db.session.commit()

    flash(f"Kudos #{kudos_id} permanently deleted.", "success")
    return redirect(url_for("admin_panel"))


# ---------- Database Initialisation ----------

def init_db():
    """Create database tables if they don't exist."""
    with app.app_context():
        db.create_all()


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
