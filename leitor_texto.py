def ler_artistas(texto):
    nomes = (linha.strip() for linha in texto.splitlines())
    return list(dict.fromkeys(nome for nome in nomes if nome))


def ler_musicas(texto):
    musicas, ignoradas = [], []
    for linha in ler_artistas(texto):
        for separador in (" - ", " – ", " | "):
            if separador in linha:
                musicas.append(linha.split(separador, 1))
                break
        else:
            ignoradas.append(linha)
    return musicas, ignoradas
