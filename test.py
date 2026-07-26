from flask import Flask
import requests

app = Flask(__name__)

@app.route("/")
def home():
    r = requests.get(
        "https://api.themoviedb.org/3/search/movie",
        params={
            "api_key": "d426747adb717c7b6f3023069afde395",
            "query": "Matrix"
        },
        timeout=10
    )
    return r.text

if __name__ == "__main__":
    app.run(debug=True)