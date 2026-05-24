"""
Implementação manual dos algoritmos de ordenação Bubble Sort e Merge Sort.
Ambos retornam métricas de tempo de execução e dados ordenados.
"""

import time


def bubble_sort(lista, criterio):
    """
    Ordena uma lista de dicionários usando Bubble Sort (O(n²)).
    Parâmetros:
        lista (list): lista de dicionários (ex: alunos).
        criterio (str): chave do dicionário para ordenação ('nome', 'rgm', 'debito').
    Retorna:
        dict: { "dados": list, "tempo_ms": float, "algoritmo": "Bubble Sort", "total": int }
    """
    dados = lista[:]  # copia para não alterar original
    n = len(dados)

    inicio = time.perf_counter()
    for i in range(n - 1):
        for j in range(n - i - 1):
            trocar = False
            if criterio == 'nome':
                if dados[j].get('nome', '').lower() > dados[j + 1].get('nome', '').lower():
                    trocar = True
            elif criterio == 'rgm':
                if dados[j].get('rgm', '') > dados[j + 1].get('rgm', ''):
                    trocar = True
            elif criterio == 'debito':
                # Ordena por status_pagamento: inadimplente primeiro, pendente, em_dia
                ordem = {'inadimplente': 3, 'pendente': 2, 'em_dia': 1}
                status_j = ordem.get(dados[j].get('status_pagamento', 'em_dia'), 0)
                status_j1 = ordem.get(dados[j + 1].get('status_pagamento', 'em_dia'), 0)
                if status_j < status_j1:
                    trocar = True
            if trocar:
                dados[j], dados[j + 1] = dados[j + 1], dados[j]
    fim = time.perf_counter()

    tempo_ms = (fim - inicio) * 1000
    return {
        "dados": dados,
        "tempo_ms": round(tempo_ms, 3),
        "algoritmo": "Bubble Sort",
        "total": n
    }


def _merge(esquerda, direita, criterio):
    """Mescla duas listas ordenadas de acordo com o critério."""
    resultado = []
    i = j = 0
    while i < len(esquerda) and j < len(direita):
        if criterio == 'nome':
            condicao = esquerda[i].get('nome', '').lower() <= direita[j].get('nome', '').lower()
        elif criterio == 'rgm':
            condicao = esquerda[i].get('rgm', '') <= direita[j].get('rgm', '')
        elif criterio == 'debito':
            ordem = {'inadimplente': 3, 'pendente': 2, 'em_dia': 1}
            status_e = ordem.get(esquerda[i].get('status_pagamento', 'em_dia'), 0)
            status_d = ordem.get(direita[j].get('status_pagamento', 'em_dia'), 0)
            condicao = status_e >= status_d
        else:
            condicao = True
        if condicao:
            resultado.append(esquerda[i])
            i += 1
        else:
            resultado.append(direita[j])
            j += 1
    resultado.extend(esquerda[i:])
    resultado.extend(direita[j:])
    return resultado


def _merge_sort_interno(lista, criterio):
    """Função recursiva do Merge Sort."""
    if len(lista) <= 1:
        return lista
    meio = len(lista) // 2
    esquerda = _merge_sort_interno(lista[:meio], criterio)
    direita = _merge_sort_interno(lista[meio:], criterio)
    return _merge(esquerda, direita, criterio)


def merge_sort(lista, criterio):
    """
    Ordena uma lista de dicionários usando Merge Sort (O(n log n)).
    Parâmetros:
        lista (list): lista de dicionários.
        criterio (str): 'nome', 'rgm' ou 'debito'.
    Retorna:
        dict: { "dados": list ordenada, "tempo_ms": float, "algoritmo": "Merge Sort", "total": int }
    """
    dados = lista[:]
    inicio = time.perf_counter()
    ordenada = _merge_sort_interno(dados, criterio)
    fim = time.perf_counter()

    tempo_ms = (fim - inicio) * 1000
    return {
        "dados": ordenada,
        "tempo_ms": round(tempo_ms, 3),
        "algoritmo": "Merge Sort",
        "total": len(ordenada)
    }