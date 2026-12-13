# List To Playlist

Cria uma playlist privada no Spotify a partir de até 5 cantores e/ou de uma lista no formato `Música - Artista`, com capa opcional.

## Rodar

1. Copie `.env.example` para `.env` e preencha.
2. `pip install -r requirements.txt`
3. `flask --app aplicacao run`

## Limite

Em modo de desenvolvimento, o Spotify só libera até 5 usuários cadastrados no painel.

## Deploy (Render)

- Start Command: `gunicorn aplicacao:app --timeout 600`
- Variáveis de ambiente obrigatórias: `SECRET_KEY`, `SPOTIPY_CLIENT_ID`, `SPOTIPY_CLIENT_SECRET` e `SPOTIPY_REDIRECT_URI` (a URL do site + `/callback`, igual à cadastrada no painel do Spotify).
- Sem `SECRET_KEY` o app não inicia e o Render continua mostrando a versão antiga.

