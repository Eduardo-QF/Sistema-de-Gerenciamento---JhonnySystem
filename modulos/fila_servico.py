"""
Módulo de gerenciamento da fila de atendimento (FIFO).
Utiliza a estrutura Fila implementada do zero e registra métricas.
"""

from datetime import datetime
from estruturas.fila import Fila
from modulos import metricas

# Instância global da fila
_fila = Fila()

# Lista para armazenar tempos de espera dos atendimentos já realizados (em segundos)
_tempos_espera = []


def entrar_na_fila(id_aluno: int, nome_aluno: str, servico: str):
    """
    Adiciona um aluno à fila.
    O campo 'horario_chamado' registra o momento exato de entrada e serve como
    identificador único do chamado (substitui o uso de id_aluno como chave da fila).
    Retorna o item inserido.
    """
    agora = datetime.now()
    item = {
        "horario_chamado": agora.isoformat(),  # identificador único do chamado
        "id_aluno": id_aluno,
        "nome_aluno": nome_aluno,
        "servico": servico,
        "horario_entrada": agora.isoformat()
    }
    _fila.enqueue(item)
    metricas.atualizar_max_fila(_fila.tamanho())
    return item


def chamar_proximo():
    """
    Remove o primeiro da fila e calcula o tempo de espera.
    Retorna o item atendido ou None.
    """
    item = _fila.dequeue()
    if item:
        entrada = datetime.fromisoformat(item["horario_entrada"])
        espera = (datetime.now() - entrada).total_seconds()
        _tempos_espera.append(espera)
    return item


def proximo_sem_remover():
    """
    Retorna o primeiro da fila sem remover.
    """
    return _fila.peek()


def listar_fila():
    """
    Retorna todos os itens da fila como lista.
    """
    return _fila.listar()


def tamanho_fila():
    """
    Retorna o tamanho atual da fila.
    """
    return _fila.tamanho()


def tempo_medio_espera():
    """
    Calcula o tempo médio de espera em segundos.
    """
    if not _tempos_espera:
        return 0.0
    return sum(_tempos_espera) / len(_tempos_espera)