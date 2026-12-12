import json
import secrets
import tempfile
from pathlib import Path

from flask import Flask, redirect, render_template, request, session
from spotipy.cache_handler import MemoryCacheHandler
from spotipy.oauth2 import SpotifyOAuth

import cliente_spotify as spotify
import configuracao
import leitor_texto

app = Flask(__name__)
app.secret_key = configuracao.CHAVE_SECRETA
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
PASTA = Path(tempfile.gettempdir())


def autenticacao():
    return SpotifyOAuth(
        client_id=configuracao.ID_CLIENTE,
        client_secret=configuracao.SEGREDO_CLIENTE,
        redirect_uri=configuracao.URL_RETORNO,
        scope="playlist-modify-private playlist-modify-public ugc-image-upload",
        cache_handler=MemoryCacheHandler(),
        show_dialog=True,
    )


def arquivo_pedido():
    return PASTA / f"pedido_{session['pedido']}.json"


def erro(mensagem, codigo=400):
    return render_template("erro.html", mensagem=mensagem), codigo


@app.errorhandler(413)
def arquivo_grande(_):
    return erro("A foto é grande demais. Use uma imagem de até 20 MB.", 413)


@app.route("/")
def inicio():
    return render_template("inicio.html")


@app.route("/gerador")
def gerador():
    session.setdefault("protecao", secrets.token_hex(16))
    return render_template("gerador.html")


@app.before_request
def conferir_formulario():
    if request.method == "POST" and request.form.get("protecao") != session.get("protecao", object()):
        return erro("Sessão expirada. Volte ao início.")


@app.route("/gerar", methods=["POST"])
def gerar():
    artistas = leitor_texto.ler_artistas(request.form.get("artistas", ""))
    musicas, ignoradas = leitor_texto.ler_musicas(request.form.get("musicas", ""))
    if not artistas and not musicas:
        return erro("Escreva ao menos um cantor ou uma música no formato Música - Artista.")
    if len(artistas) > 5:
        return erro("Use no máximo 5 cantores por playlist.")
    foto = request.files.get("foto")
    try:
        capa = spotify.preparar_foto(foto) if foto and foto.filename else None
    except (OSError, ValueError):
        return erro("Não consegui ler essa foto. Use JPG ou PNG.")
    session["pedido"] = secrets.token_hex(16)
    pedido = {"nome": request.form.get("nome", "").strip() or "Minha Playlist",
              "artistas": artistas, "musicas": musicas, "ignoradas": ignoradas, "capa": capa}
    # Guarda em arquivo porque o cookie só comporta cerca de 4 KB
    arquivo_pedido().write_text(json.dumps(pedido))
    session["estado"] = secrets.token_urlsafe(16)
    return redirect(autenticacao().get_authorize_url(state=session["estado"]))


@app.route("/callback")
def retorno():
    codigo = request.args.get("code")
    estado = session.pop("estado", None)
    if not codigo or not estado or request.args.get("state") != estado:
        return erro("Não foi possível entrar no Spotify.")
    try:
        chave = autenticacao().get_access_token(codigo, as_dict=False, check_cache=False)
        pedido = json.loads(arquivo_pedido().read_text())
    except Exception as falha:
        print(falha)
        return erro("Não foi possível entrar no Spotify.")
    arquivo_pedido().write_text(json.dumps({**pedido, "chave": chave}))
    return render_template("carregando.html")


@app.route("/criar", methods=["POST"])
def criar():
    try:
        pedido = json.loads(arquivo_pedido().read_text())
        arquivo_pedido().unlink()
        chave = pedido["chave"]
        faixas, nao_encontradas = [], list(pedido["ignoradas"])
        for nome in pedido["artistas"]:
            artista = spotify.buscar_artista(chave, nome)
            if artista:
                faixas += spotify.faixas_do_artista(chave, artista["id"])
            else:
                nao_encontradas.append(nome)
        for musica, artista in pedido["musicas"]:
            faixa = spotify.buscar_musica(chave, musica, artista)
            if faixa:
                faixas.append(faixa)
            else:
                nao_encontradas.append(f"{musica} - {artista}")
        faixas = list({f["uri"]: f for f in faixas}.values())[:10000]
        if not faixas:
            return erro("Nada foi encontrado no Spotify.")
        playlist = spotify.criar_playlist(chave, pedido["nome"], faixas)
    except spotify.ErroSpotify as falha:
        return erro(str(falha), 502)
    except Exception as falha:
        print(falha)
        return erro("Algo deu errado. Tente novamente.", 500)
    aviso = None
    if pedido["capa"]:
        try:
            spotify.enviar_foto(chave, playlist["id"], pedido["capa"])
        except Exception:
            aviso = "A playlist foi criada, mas a foto não subiu."
    return render_template("resultado.html", nome=pedido["nome"], faixas=faixas, capa=pedido["capa"], aviso=aviso,
                           link=playlist["external_urls"]["spotify"], nao_encontradas=nao_encontradas)


if __name__ == "__main__":
    app.run()
