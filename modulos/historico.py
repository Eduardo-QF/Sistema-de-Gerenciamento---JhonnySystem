"""
Módulo de gerenciamento do histórico de ações (Pilha LIFO).
Mantém uma instância global da Pilha e oferece funções para empilhar,
desempilhar e consultar ações.
"""

import time
from modulos import metricas
from datetime import datetime
from estruturas.pilha import Pilha

# Instância global da pilha de auditoria
_pilha_historico = Pilha()


def push_acao(tipo_acao: str, dados_anteriores: dict):
    """
    Empilha uma ação no histórico.
    Parâmetros:
        tipo_acao: descrição da ação (ex.: 'exclusao_aluno').
        dados_anteriores: dicionário com os dados antes da alteração.
    """
    acao = {
        "tipo_acao": tipo_acao,
        "dados_anteriores": dados_anteriores,
        "timestamp": datetime.now().isoformat()
    }
    _pilha_historico.push(acao)


def pop_acao():
    """
    Desempilha a última ação.
    Retorna: dicionário da ação ou None.
    """
    return _pilha_historico.pop()


def peek_acao():
    """
    Retorna o topo da pilha sem remover.
    """
    return _pilha_historico.peek()


def listar_acoes():
    """
    Retorna todas as ações do histórico (lista Python).
    """
    return _pilha_historico.listar()


def profundidade_historico():
    """
    Retorna a quantidade de ações na pilha.
    """
    return _pilha_historico.profundidade()


def push_acao(tipo_acao: str, dados_anteriores: dict):
    inicio = time.perf_counter()
    acao = {
        "tipo_acao": tipo_acao,
        "dados_anteriores": dados_anteriores,
        "timestamp": datetime.now().isoformat()
    }
    _pilha_historico.push(acao)
    fim = time.perf_counter()
    metricas.registrar_push((fim - inicio) * 1000)


def pop_acao():
    inicio = time.perf_counter()
    acao = _pilha_historico.pop()
    fim = time.perf_counter()
    metricas.registrar_pop((fim - inicio) * 1000)
    return acao