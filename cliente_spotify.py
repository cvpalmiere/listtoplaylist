import base64
import io
import time

import requests
from PIL import Image, ImageOps

BASE = "https://api.spotify.com/v1"


class ErroSpotify(Exception):
    pass


def chamar(chave, metodo, caminho, **opcoes):
    cabecalhos = {"Authorization": f"Bearer {chave}", **opcoes.pop("cabecalhos", {})}
    for tentativa in range(5):
        try:
            resposta = requests.request(metodo, BASE + caminho, headers=cabecalhos, timeout=20, **opcoes)
        except (requests.ConnectionError, requests.Timeout):
            if tentativa == 4:
                raise ErroSpotify("Não consegui falar com o Spotify. Confira sua internet e tente de novo.")
            # Falha de rede costuma ser passageira, por isso espera e tenta de novo
            time.sleep(2 * (tentativa + 1))
            continue
        if resposta.status_code != 429:
            break
        espera = int(resposta.headers.get("Retry-After", 5))
        # Espera longa significa cota esgotada, por isso desiste em vez de travar
        if espera > 30:
            break
        time.sleep(espera)
    if resposta.status_code == 429:
        raise ErroSpotify("O limite do Spotify foi atingido. Tente mais tarde.")
    if resposta.status_code >= 400:
        print(metodo, caminho, resposta.status_code, resposta.text)
        raise ErroSpotify("O Spotify recusou o pedido. Confira se sua conta está liberada no app.")
    return resposta.json() if resposta.content and resposta.status_code != 202 else {}


def paginar(chave, caminho, parametros):
    inicio = 0
    while True:
        pagina = chamar(chave, "GET", caminho, params={**parametros, "offset": inicio})
        yield from pagina["items"]
        if not pagina.get("next"):
            return
        inicio += len(pagina["items"])


def buscar_artista(chave, nome):
    busca = chamar(chave, "GET", "/search", params={"q": nome, "type": "artist", "limit": 10})
    achados = busca["artists"]["items"]
    # Prefere o nome idêntico por conta de artistas com nomes parecidos
    iguais = [a for a in achados if a["name"].casefold() == nome.casefold()]
    return (iguais or achados or [None])[0]


def resumir(faixa):
    return {"uri": faixa["uri"], "titulo": faixa["name"], "artista": ", ".join(a["name"] for a in faixa["artists"])}


def faixas_do_artista(chave, id_artista):
    faixas = {}
    filtros = {"include_groups": "album,single", "limit": 10}
    for album in paginar(chave, f"/artists/{id_artista}/albums", filtros):
        for faixa in paginar(chave, f"/albums/{album['id']}/tracks", {"limit": 50}):
            if any(a["id"] == id_artista for a in faixa["artists"]):
                # Usa o título como chave para não repetir a música de single e álbum
                faixas.setdefault(faixa["name"].casefold(), resumir(faixa))
    return list(faixas.values())


def buscar_musica(chave, musica, artista):
    busca = chamar(chave, "GET", "/search", params={"q": f"{musica} {artista}", "type": "track", "limit": 1})
    achadas = busca["tracks"]["items"]
    return resumir(achadas[0]) if achadas else None


def criar_playlist(chave, nome, faixas):
    playlist = chamar(chave, "POST", "/me/playlists", json={"name": nome, "public": False})
    for i in range(0, len(faixas), 100):
        chamar(chave, "POST", f"/playlists/{playlist['id']}/items", json={"uris": [f["uri"] for f in faixas[i:i + 100]]})
    return playlist


def preparar_foto(arquivo):
    imagem = ImageOps.exif_transpose(Image.open(arquivo)).convert("RGB")
    imagem = ImageOps.fit(imagem, (640, 640))
    for qualidade in (90, 75, 60, 45, 30):
        memoria = io.BytesIO()
        imagem.save(memoria, "JPEG", quality=qualidade)
        codificada = base64.b64encode(memoria.getvalue())
        # O Spotify só aceita capa de até 256 KB
        if len(codificada) <= 256_000:
            return codificada.decode()
    raise ValueError("Foto grande demais")


def enviar_foto(chave, id_playlist, foto):
    chamar(chave, "PUT", f"/playlists/{id_playlist}/images", data=foto, cabecalhos={"Content-Type": "image/jpeg"})
