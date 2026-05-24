"""
Implementação de Pilha LIFO (Last In, First Out) com nós encadeados.
Operações de push e pop no topo com complexidade O(1).
"""


class _No:
    def __init__(self, item):
        self.item = item
        self.anterior = None


class Pilha:
    """
    Pilha encadeada para histórico de ações (auditoria).
    """

    def __init__(self):
        self._topo = None
        self._profundidade = 0

    def push(self, acao):
        """
        Empilha uma nova ação no topo.
        Complexidade: O(1).
        Parâmetro: acao (dict com tipo_acao, dados_anteriores, timestamp).
        """
        novo = _No(acao)
        novo.anterior = self._topo
        self._topo = novo
        self._profundidade += 1

    def pop(self):
        """
        Desempilha e retorna a ação do topo.
        Complexidade: O(1).
        Retorna: ação removida (dict) ou None se vazia.
        """
        if self._topo is None:
            return None
        acao = self._topo.item
        self._topo = self._topo.anterior
        self._profundidade -= 1
        return acao

    def peek(self):
        """
        Retorna a ação do topo sem removê-la.
        Complexidade: O(1).
        Retorna: ação do topo (dict) ou None.
        """
        return self._topo.item if self._topo else None

    def profundidade(self):
        """
        Retorna a quantidade de ações na pilha.
        Complexidade: O(1).
        """
        return self._profundidade

    def listar(self):
        """
        Converte a pilha em lista Python (do topo para a base).
        Complexidade: O(n).
        Retorna: list com as ações.
        """
        resultado = []
        atual = self._topo
        while atual:
            resultado.append(atual.item)
            atual = atual.anterior
        return resultado