import requests

def search_track(sp, musica, artista):
    try:
        query = f"{musica} {artista}"
        resultado = sp.search(q=query, type='track', limit=1)
        items = resultado['tracks']['items']
        if items:
            return items[0]['id']
        print(f"⚠️ Nao encontrado: {musica} - {artista} (0 resultados para query='{query}')")
        return None
    except Exception as e:
        status = getattr(getattr(e, 'http_status', None), '__str__', lambda: '?')()
        print(f"❌ Erro ao buscar '{musica} - {artista}': {e}")
        return None

def create_playlist(access_token, nome, track_ids):
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # 1) Criar playlist — endpoint novo pós-migração de fev/2026
    resp = requests.post(
        "https://api.spotify.com/v1/me/playlists",
        headers=headers,
        json={"name": nome, "public": False}
    )
    if resp.status_code >= 400:
        print("Erro ao criar playlist:", resp.status_code, resp.text)
    resp.raise_for_status()
    playlist = resp.json()
    playlist_id = playlist["id"]

    # 2) Adicionar faixas — endpoint novo: /items (não mais /tracks)
    uris = [f"spotify:track:{tid}" for tid in track_ids]
    for i in range(0, len(uris), 100):  # Spotify limita 100 URIs por request
        chunk = uris[i:i + 100]
        add_resp = requests.post(
            f"https://api.spotify.com/v1/playlists/{playlist_id}/items",
            headers=headers,
            json={"uris": chunk}
        )
        if add_resp.status_code >= 400:
            print("Erro ao adicionar faixas:", add_resp.status_code, add_resp.text)
        add_resp.raise_for_status()

    return playlist["external_urls"]["spotify"]