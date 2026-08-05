import re

def parse_raw_text(texto):
    linhas = texto.strip().split('\n')
    musicas = []
    
    for linha in linhas:
        linha = linha.strip()
        if not linha:
            continue
        
        separadores = [' - ', ' – ', ' por ', ' de ', ' | ']
        artista = None
        nome_musica = None
        
        for sep in separadores:
            if sep in linha:
                partes = linha.split(sep, 1)
                nome_musica = partes[0].strip()
                artista = partes[1].strip()
                break
        
        if not artista or not nome_musica:
            continue
        
        musicas.append({
            'artista': artista,
            'musica': nome_musica
        })
    
    return musicas