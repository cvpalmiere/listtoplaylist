import os
from dotenv import load_dotenv

load_dotenv()

CHAVE_SECRETA = os.environ["SECRET_KEY"]
ID_CLIENTE = os.environ["SPOTIPY_CLIENT_ID"]
SEGREDO_CLIENTE = os.environ["SPOTIPY_CLIENT_SECRET"]
URL_RETORNO = os.getenv("SPOTIPY_REDIRECT_URI", "https://listtoplaylist.onrender.com/callback")
