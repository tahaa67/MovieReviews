import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash


def GetDB():
    db = sqlite3.connect(".database/movies.db")
    db.row_factory = sqlite3.Row
    return db


def GetAllReviews():
    db = GetDB()
    reviews = db.execute("""
        SELECT Reviews.id,
               Reviews.movie,
               Reviews.review,
               Reviews.rating,
               Reviews.review_date,
               Reviews.poster,
               Users.username,

               -- Like count
               (SELECT COUNT(*)
                FROM Likes
                WHERE Likes.review_id = Reviews.id) AS likes,

               -- Comment count
               (SELECT COUNT(*)
                FROM Comments
                WHERE Comments.review_id = Reviews.id) AS comments

        FROM Reviews
        JOIN Users ON Reviews.user_id = Users.id
        ORDER BY review_date DESC
    """).fetchall()
    db.close()
    return reviews


def RegisterUser(username,password):
    db=GetDB()
    db.execute("INSERT INTO Users(username,password) VALUES(?,?)",
               (username,generate_password_hash(password)))
    db.commit()


def CheckLogin(username,password):
    db=GetDB()
    user=db.execute("SELECT * FROM Users WHERE username=?",
                    (username,)).fetchone()
    if user and check_password_hash(user['password'],password):
        return user
    return None


import requests


def get_movie_poster(movie):
    api_key = "a18af6762f570709622c9c910c5cf3ba"

    url = f"https://api.themoviedb.org/3/search/movie?api_key={api_key}&query={movie}"
    response = requests.get(url).json()

    if response["results"] and response["results"][0]["poster_path"]:
        poster_path = response["results"][0]["poster_path"]
        return f"https://image.tmdb.org/t/p/w500{poster_path}"

    return "https://via.placeholder.com/200x300?text=No+Poster"


def AddReview(user_id, movie, review, rating, date):
    db = GetDB()

    poster = get_movie_poster(movie)

    db.execute("""
        INSERT INTO Reviews(user_id, movie, review, rating, review_date, poster)
        VALUES (?,?,?,?,?,?)
    """, (user_id, movie, review, rating, date, poster))

    db.commit()
    db.close()


def AddLike(review_id, user_id):
    db = GetDB()
    try:
        db.execute(
            "INSERT INTO Likes(review_id, user_id) VALUES(?,?)",
            (review_id, user_id)
        )
        db.commit()
    except:
        pass
    db.close()


def CountLikes(review_id):
    db = GetDB()
    count = db.execute(
        "SELECT COUNT(*) as c FROM Likes WHERE review_id=?",
        (review_id,)
    ).fetchone()["c"]
    db.close()
    return count

def AddComment(review_id, user_id, comment, date):
    db = GetDB()
    db.execute(
        "INSERT INTO Comments(review_id,user_id,comment,comment_date)"
        " VALUES (?,?,?,?)",
        (review_id, user_id, comment, date)
    )
    db.commit()
    db.close()


def GetComments(review_id):
    db = GetDB()
    comments = db.execute("""
        SELECT Comments.comment,
               Comments.comment_date,
               Users.username
        FROM Comments
        JOIN Users ON Comments.user_id = Users.id
        WHERE review_id=?
        ORDER BY comment_date DESC
    """, (review_id,)).fetchall()
    db.close()
    return comments 