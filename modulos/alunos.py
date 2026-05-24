"""
Módulo de negócio para gestão de alunos.
Utiliza a lista encadeada (estruturas/lista.py) como estrutura em memória
e o banco de dados PostgreSQL para persistência.
"""

from typing import Optional, Dict, Any, List
from estruturas.lista import ListaEncadeada
from database import obter_conexao
from datetime import date

# Instância global da lista encadeada que mantém os alunos em memória
_lista_alunos = ListaEncadeada()


def carregar_alunos_do_banco():
    """
    Carrega todos os alunos do banco de dados para a lista encadeada em memória.
    Deve ser chamada na inicialização do servidor.
    Complexidade: O(n) — n = número de registros no banco.
    """
    global _lista_alunos
    _lista_alunos = ListaEncadeada()  # reseta a lista
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        # Note: psycopg2 não suporta dictionary=True. Usaremos RealDictCursor ou simples
        # retornaremos colunas por índice e construiremos dicionário manualmente.
        cursor.execute("""
            SELECT a.id, a.nome, a.rgm, a.plano_id, a.status_pagamento, a.data_matricula,
                   p.nome AS plano_nome, p.valor AS plano_valor
            FROM alunos a
            LEFT JOIN planos p ON a.plano_id = p.id
            ORDER BY a.nome
        """)
        colunas = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            aluno = dict(zip(colunas, row))
            # Converte date para string para facilitar serialização JSON
            if isinstance(aluno.get('data_matricula'), date):
                aluno['data_matricula'] = aluno['data_matricula'].isoformat()
            _lista_alunos.inserir(aluno)
    finally:
        cursor.close()
        conexao.close()


def listar_alunos() -> List[Dict[str, Any]]:
    """
    Retorna todos os alunos da lista encadeada como lista Python.
    Complexidade: O(n).
    """
    return _lista_alunos.percorrer()


def buscar_aluno_por_id(id_aluno: int) -> Optional[Dict[str, Any]]:
    """
    Busca um aluno pelo ID percorrendo a lista encadeada.
    Complexidade: O(n).
    """
    for aluno in _lista_alunos.percorrer():
        if aluno.get('id') == id_aluno:
            return aluno
    return None


def buscar_por_rgm(rgm: str) -> Optional[Dict[str, Any]]:
    """
    Busca linear por RGM na lista encadeada.
    Complexidade: O(n).
    """
    return _lista_alunos.buscar_por_rgm(rgm)


def buscar_por_nome(nome: str) -> Optional[Dict[str, Any]]:
    """
    Busca linear por nome na lista encadeada (case-insensitive).
    Complexidade: O(n).
    """
    return _lista_alunos.buscar_por_nome(nome)


def cadastrar_aluno(dados: Dict[str, Any]) -> Dict[str, Any]:
    """
    Insere um novo aluno no banco de dados e na lista encadeada.
    Complexidade: O(1) na lista (insere no fim).
    Parâmetros:
        dados: dict com nome, rgm, plano_id, status_pagamento (opcional), data_matricula.
    Retorna: dict do aluno inserido (com ID gerado).
    """
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO alunos (nome, rgm, plano_id, status_pagamento, data_matricula)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
        """, (
            dados['nome'],
            dados['rgm'],
            dados.get('plano_id'),
            dados.get('status_pagamento', 'em_dia'),
            dados.get('data_matricula', date.today().isoformat())
        ))
        novo_id = cursor.fetchone()[0]
        conexao.commit()
        dados['id'] = novo_id
        # Busca informações do plano para enriquecer o registro em memória
        if dados.get('plano_id'):
            cursor.execute("SELECT nome, valor FROM planos WHERE id = %s", (dados['plano_id'],))
            plano = cursor.fetchone()
            if plano:
                dados['plano_nome'] = plano[0]
                dados['plano_valor'] = float(plano[1])
        _lista_alunos.inserir(dados.copy())
        return dados
    finally:
        cursor.close()
        conexao.close()


def remover_aluno(id_aluno: int) -> Optional[Dict[str, Any]]:
    """
    Remove um aluno do banco de dados e da lista encadeada.
    Complexidade: O(n) — busca linear pelo índice na lista.
    Retorna: dados do aluno removido ou None.
    """
    aluno = None
    indice = -1
    # Encontra o índice na lista encadeada
    for i, a in enumerate(_lista_alunos.percorrer()):
        if a.get('id') == id_aluno:
            aluno = a.copy()
            indice = i
            break
    if aluno is None:
        return None
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM alunos WHERE id = %s", (id_aluno,))
        conexao.commit()
        _lista_alunos.remover(indice)
        return aluno
    finally:
        cursor.close()
        conexao.close()


def buscar_alunos(query: str) -> List[Dict[str, Any]]:
    """
    Busca alunos por nome ou RGM contendo a string de consulta.
    Percorre toda a lista encadeada (O(n)).
    Retorna lista de alunos que correspondem ao critério.
    """
    resultado = []
    q = query.lower()
    for aluno in _lista_alunos.percorrer():
        if q in aluno.get('nome', '').lower() or q in aluno.get('rgm', '').lower():
            resultado.append(aluno)
    return resultado