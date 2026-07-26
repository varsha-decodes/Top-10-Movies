from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
import requests
import os
from dotenv import load_dotenv
load_dotenv()

tmdb_search_api = "https://api.themoviedb.org/3/search/movie"
tmdb_search_token = os.getenv("TMDB_PWD")
tmdb_movie_info = "https://api.themoviedb.org/3/movie"
tmdb_api_key = os.getenv("TMDB_API_KEY")
MOVIE_DB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"

print(repr(tmdb_movie_info))
print(repr(tmdb_api_key))

class AddForm(FlaskForm):
    title = StringField(label="Enter a Movie title to Search",validators=[DataRequired()])
    search = SubmitField(label="Search Movie")

class EditForm(FlaskForm):
    new_rating = StringField(label="Your review out of 10 e.g. 7.8",validators=[DataRequired()])
    new_review = StringField(label="Your review", validators=[DataRequired()])
    change = SubmitField(label="Done")


app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///movies-collection.db"
Bootstrap5(app)

# CREATE DB
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app=app)

# CREATE TABLE

class Movie(db.Model):
    id = mapped_column(Integer,primary_key=True)
    title = mapped_column(String(100),unique=True)
    year = mapped_column(Integer)
    description = mapped_column(String(250))
    rating = mapped_column(Float)
    ranking = mapped_column(Integer)
    review = mapped_column(String(200))
    img_url = mapped_column(String(200))

# with app.app_context():
#     # db.create_all()
#     new_movie = Movie(title="Avatar The Way of Water",
#     year=2022,
#     description="Set more than a decade after the events of the first film, learn the story of the Sully family (Jake, Neytiri, and their kids), the trouble that follows them, the lengths they go to keep each other safe, the battles they fight to stay alive, and the tragedies they endure.",
#     rating=7.3,
#     ranking=9,
#     review="I liked the water.",
#     img_url="https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg"
# )
#     db.session.add(new_movie)
#     db.session.commit()


@app.route("/")
def home():
    result = db.session.execute(db.select(Movie).order_by(Movie.rating))
    all_movies = result.scalars().all() # convert ScalarResult to Python List
    for i in range(len(all_movies)):
        all_movies[i].ranking = len(all_movies) - i
    db.session.commit()
    return render_template("index.html",movies=all_movies)

@app.route("/edit",methods=["POST","GET"])
def edit():
    myform = EditForm()
    movie_id = request.args.get('id')
    url = f"{tmdb_movie_info}/{movie_id}"
    params = {
        "api_key": "d426747adb717c7b6f3023069afde395",
        "language": "en-US"
        } 
    print("Before request")
    response = requests.get(url=url, params=params)
    data = response.json()
    print(response.json())
    if myform.validate_on_submit():
        movie_rating = float(myform.new_rating.data)
        movie_review = myform.new_review.data
        new_movie = Movie(
            title = data['original_title'],
            year=int(data['release_date'].split('-')[0]),
            description=data['overview'],
            rating = movie_rating,
            review = movie_review,
            img_url=f"{MOVIE_DB_IMAGE_URL}{data['poster_path']}"
        )
        db.session.add(new_movie)
        db.session.commit()
        return redirect(url_for('home'))

    return render_template("edit.html",movie=data,form=myform)

@app.route('/delete')
def delete():
    movie_id = request.args.get('id')
    movie_to_remove = db.get_or_404(Movie,movie_id)
    db.session.delete(movie_to_remove)
    db.session.commit()
    return redirect(url_for('home'))

@app.route('/add',methods=["POST","GET"])
def add():
    addform = AddForm()
    if addform.validate_on_submit():
        print("Before request")
        try:
            r = requests.get(
            "https://api.themoviedb.org/3/search/movie",
            params={
                "api_key": "d426747adb717c7b6f3023069afde395",
                "query": addform.title.data
            },
        timeout=10
    )
            print(r.status_code)
            data = r.json()['results']
            return render_template("select.html", movies=data)
        except Exception as e:
            print(type(e))
            print(e)
    return render_template("add.html", form = addform)

if __name__ == '__main__':
    app.run(debug=True,use_reloader=False)
