from flask import Flask, redirect, request, session, url_for, render_template
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

def get_spotify_oauth():
    return SpotifyOAuth(
        client_id=os.getenv("SPOTIFY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIFY_REDIRECT_URI"),
        scope="user-top-read user-read-recently-played playlist-modify-public"
    )

@app.route("/")
def index():
    return '<a href="/login">Login with Spotify</a>'

@app.route("/login")
def login():
    auth_url = get_spotify_oauth().get_authorize_url()
    return redirect(auth_url)

@app.route("/callback")
def callback():
    code = request.args.get("code")
    token_info = get_spotify_oauth().get_access_token(code)
    session["token_info"] = token_info
    return redirect(url_for("dashboard"))

@app.route("/dashboard")
def dashboard():
    token_info = session.get("token_info")
    if not token_info:
        return redirect(url_for("login"))
    sp = spotipy.Spotify(auth=token_info["access_token"])
    top_artists = sp.current_user_top_artists(limit=10)
    print(top_artists["items"][0])
    top_tracks = sp.current_user_top_tracks(limit=10)
    artist_names = [a["name"] for a in top_artists["items"]]
    artist_popularity = list(range(10, 0, -1))
    return render_template("dashboard.html",
        artist_names=artist_names,
        artist_popularity=artist_popularity,
        tracks=top_tracks["items"]
    )
@app.route("/visualization")
def visualization():
    token_info = session.get("token_info")
    if not token_info:
        return redirect(url_for("login"))
    sp = spotipy.Spotify(auth=token_info["access_token"])
    top_artists = sp.current_user_top_artists(limit=20)
    artists = []
    for i, artist in enumerate(top_artists["items"]):
        artists.append({
            "name": artist["name"],
            "rank": i + 1,
            "genre": artist.get("genres", ["unknown"])[0] if artist.get("genres") else "unknown",
            "image": artist["images"][0]["url"] if artist["images"] else ""
        })
    print("Artists count:", len(artists))
    print("First artist:", artists[0] if artists else "none")
    return render_template("visualization.html", artists=artists)

if __name__ == "__main__":
    app.run(debug=True)