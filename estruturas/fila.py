"""
Implementação de Fila FIFO (First In, First Out) com nós encadeados.
Utiliza referências para início (frente) e fim (traseira) para operações O(1).
"""


class _No:
    def __init__(self, item):
        self.item = item
        self.proximo = None


class Fila:
    """
    Fila encadeada com operações de enqueue, dequeue, peek e listagem.
    """

    def __init__(self):
        self._frente = None
        self._traseira = None
        self._tamanho = 0

    def enqueue(self, item):
        """
        Insere um novo item no final da fila.
        Complexidade: O(1) – insere no ponteiro traseira.
        Parâmetro: item (dict com id_aluno, nome_aluno, servico, horario_entrada).
        """
        novo = _No(item)
        if self._traseira is None:
            self._frente = novo
            self._traseira = novo
        else:
            self._traseira.proximo = novo
            self._traseira = novo
        self._tamanho += 1

    def dequeue(self):
        """
        Remove e retorna o primeiro item da fila.
        Complexidade: O(1) – remove da frente.
        Retorna: item removido ou None se vazia.
        """
        if self._frente is None:
            return None
        item = self._frente.item
        self._frente = self._frente.proximo
        if self._frente is None:
            self._traseira = None
        self._tamanho -= 1
        return item

    def peek(self):
        """
        Retorna o primeiro item sem removê-lo.
        Complexidade: O(1).
        Retorna: primeiro item ou None.
        """
        return self._frente.item if self._frente else None

    def tamanho(self):
        """
        Retorna a quantidade de itens na fila.
        Complexidade: O(1).
        """
        return self._tamanho

    def listar(self):
        """
        Converte a fila em lista Python (para exibição).
        Complexidade: O(n).
        Retorna: list com os itens na ordem FIFO.
        """
        resultado = []
        atual = self._frente
        while atual:
            resultado.append(atual.item)
            atual = atual.proximo
        return resultado