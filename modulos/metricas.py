"""
Módulo de telemetria para armazenar métricas de desempenho das estruturas.
Mantém valores compartilhados globalmente.
"""

import time

# Últimos tempos de ordenação
ultimo_bubble_sort_ms = 0.0
ultimo_merge_sort_ms = 0.0
ultima_busca_ms = 0.0

# Últimos tempos de push e pop na pilha
ultimo_push_ms = 0.0
ultimo_pop_ms = 0.0

# Fila
tamanho_maximo_fila = 0

# Funções auxiliares para registrar métricas
def registrar_ordenacao(bubble_ms: float, merge_ms: float):
    global ultimo_bubble_sort_ms, ultimo_merge_sort_ms
    ultimo_bubble_sort_ms = bubble_ms
    ultimo_merge_sort_ms = merge_ms

def registrar_busca(tempo_ms: float):
    global ultima_busca_ms
    ultima_busca_ms = tempo_ms

def registrar_push(tempo_ms: float):
    global ultimo_push_ms
    ultimo_push_ms = tempo_ms

def registrar_pop(tempo_ms: float):
    global ultimo_pop_ms
    ultimo_pop_ms = tempo_ms

def atualizar_max_fila(tamanho: int):
    global tamanho_maximo_fila
    if tamanho > tamanho_maximo_fila:
        tamanho_maximo_fila = tamanho