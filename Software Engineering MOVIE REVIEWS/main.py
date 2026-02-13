from flask import Flask, render_template, request, session, redirect
import db

app = Flask(__name__)
app.secret_key = "movies"


@app.route("/")
def Home():
    return render_template(
        "index.html",
        reviews=db.GetAllReviews()
    )


@app.route("/login", methods=["GET", "POST"])
def Login():
    if request.method == "POST":
        user = db.CheckLogin(
            request.form['username'],
            request.form['password']
        )

        if user:
            session['id'] = user['id']
            session['username'] = user['username']
            return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def Logout():
    session.clear()
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def Register():
    if request.method == "POST":
        db.RegisterUser(
            request.form['username'],
            request.form['password']
        )
        return redirect("/login")

    return render_template("register.html")


@app.route("/add", methods=["GET", "POST"])
def Add():
    if session.get('username') is None:
        return redirect("/login")

    if request.method == "POST":
        db.AddReview(
            session['id'],
            request.form['movie'],
            request.form['review'],
            request.form['rating'],
            request.form['date']
        )
        return redirect("/")

    return render_template("add.html")


@app.route("/like/<int:review_id>")
def like(review_id):
    if session.get('id'):
        db.AddLike(review_id, session['id'])
    return redirect("/")

from datetime import date

@app.route("/comment/<int:review_id>", methods=["POST"])
def comment(review_id):
    if session.get('id'):
        db.AddComment(
            review_id,
            session['id'],
            request.form['comment'],
            date.today()
        )
    return redirect("/")


app.run(debug=True)

