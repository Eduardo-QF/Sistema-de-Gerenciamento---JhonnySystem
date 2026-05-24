"""
Implementação de Lista Simplesmente Encadeada com nó (No) e ponteiro para próximo.
Complexidades seguem notação Big-O nos docstrings de cada método.
"""

# Classe interna do nó (não exportamos diretamente, mantemos privada por convenção)
class _No:
    def __init__(self, elemento):
        self.elemento = elemento
        self.proximo = None


class ListaEncadeada:
    """
    Lista encadeada que armazena elementos homogenêos (dicionários de alunos).
    Mantém referência para o início (cabeça) e fim (cauda) para otimizar inserções.
    """

    def __init__(self):
        self._cabeca = None
        self._cauda = None
        self._contador = 0

    def inserir(self, elemento):
        """
        Insere um novo elemento no fim da lista.
        Complexidade: O(1) — utiliza ponteiro _cauda.
        Parâmetro: elemento (qualquer tipo, mas no contexto um dicionário).
        """
        novo = _No(elemento)
        if self._cabeca is None:
            self._cabeca = novo
            self._cauda = novo
        else:
            self._cauda.proximo = novo
            self._cauda = novo
        self._contador += 1

    def remover(self, indice):
        """
        Remove o elemento no índice informado (0-based).
        Complexidade: O(n) — precisa percorrer até o índice-1.
        Parâmetro: indice (int) — posição a ser removida.
        Retorna: elemento removido.
        Levanta IndexError se índice inválido.
        """
        if indice < 0 or indice >= self._contador:
            raise IndexError("Índice fora dos limites da lista.")
        if indice == 0:
            removido = self._cabeca.elemento
            self._cabeca = self._cabeca.proximo
            if self._cabeca is None:
                self._cauda = None
            self._contador -= 1
            return removido
        anterior = self._cabeca
        for _ in range(indice - 1):
            anterior = anterior.proximo
        removido = anterior.proximo.elemento
        anterior.proximo = anterior.proximo.proximo
        if anterior.proximo is None:
            self._cauda = anterior
        self._contador -= 1
        return removido

    def buscar_por_rgm(self, rgm):
        """
        Busca linear pelo RGM (string) dentro dos elementos.
        Complexidade: O(n) — percorre toda a lista no pior caso.
        Retorna: elemento (dicionário) ou None se não encontrado.
        """
        atual = self._cabeca
        while atual:
            if atual.elemento.get("rgm") == rgm:
                return atual.elemento
            atual = atual.proximo
        return None

    def buscar_por_nome(self, nome):
        """
        Busca linear pelo nome (case-insensitive).
        Complexidade: O(n).
        Retorna: primeiro elemento encontrado ou None.
        """
        atual = self._cabeca
        nome_lower = nome.lower()
        while atual:
            if atual.elemento.get("nome", "").lower() == nome_lower:
                return atual.elemento
            atual = atual.proximo
        return None

    def percorrer(self):
        """
        Converte a lista encadeada para uma lista nativa Python (para uso externo).
        Complexidade: O(n) — itera todos os nós.
        Retorna: list com os elementos na ordem.
        """
        resultado = []
        atual = self._cabeca
        while atual:
            resultado.append(atual.elemento)
            atual = atual.proximo
        return resultado

    def tamanho(self):
        """
        Retorna a quantidade de elementos.
        Complexidade: O(1) — contador interno atualizado nas operações.
        """
        return self._contador