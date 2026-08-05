from flask import Flask, render_template, request, redirect, session
from datetime import datetime
from config import Config
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import spotify_client
import text_parser

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = app.config["SECRET_KEY"]

@app.route("/")
def index():
    return render_template("index.html", date=datetime.now().strftime("%d/%m"))

@app.route("/gerar", methods=["POST"])
def gerar():
    playlist_name = request.form.get("playlist_name", "Minha Playlist")
    track_list = request.form.get("track_list", "")
    
    if not track_list.strip():
        return redirect("/")
    
    musicas = text_parser.parse_raw_text(track_list)
    
    if not musicas:
        return redirect("/")
    
    session['playlist_name'] = playlist_name
    session['musicas'] = musicas
    
    return redirect("/login")

@app.route("/login")
def login():
    sp_oauth = SpotifyOAuth(
        client_id=Config.SPOTIPY_CLIENT_ID,
        client_secret=Config.SPOTIPY_CLIENT_SECRET,
        redirect_uri=Config.SPOTIPY_REDIRECT_URI,
        scope="playlist-modify-private playlist-modify-public",
        cache_path="token.json"
    )
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)

@app.route("/callback")
def callback():
    code = request.args.get('code')
    
    if not code:
        return "Erro na autenticacao com o Spotify", 400
    
    sp_oauth = SpotifyOAuth(
        client_id=Config.SPOTIPY_CLIENT_ID,
        client_secret=Config.SPOTIPY_CLIENT_SECRET,
        redirect_uri=Config.SPOTIPY_REDIRECT_URI,
        scope="playlist-modify-private playlist-modify-public",
        cache_path="token.json"
    )
    
    try:
        token_info = sp_oauth.get_access_token(code, as_dict=True)
        sp = spotipy.Spotify(auth=token_info['access_token'])
        
        playlist_name = session.get('playlist_name', 'Minha Playlist')
        musicas = session.get('musicas', [])
        
        track_ids = []
        encontradas = 0
        for item in musicas:
            track_id = spotify_client.search_track(sp, item['musica'], item['artista'])
            if track_id:
                track_ids.append(track_id)
                encontradas += 1
        
        if not track_ids:
            return "Nenhuma musica encontrada no Spotify", 400
        
        playlist_url = spotify_client.create_playlist(
            token_info['access_token'],  # Passe o token diretamente
            playlist_name, 
            track_ids
        )
        
        session.clear()
        
        return render_template("resultado.html", 
                               playlist_name=playlist_name,
                               track_count=encontradas,
                               playlist_url=playlist_url)
    
    except Exception as e:
        return f"Erro ao criar playlist: {str(e)}", 500

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)