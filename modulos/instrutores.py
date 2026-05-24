"""
Módulo de negócio para gestão de instrutores.
Operações CRUD diretas no PostgreSQL.
"""

from typing import List, Dict, Any, Optional
from database import obter_conexao


def listar_instrutores() -> List[Dict[str, Any]]:
    """Retorna todos os instrutores cadastrados."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM instrutores ORDER BY nome")
        colunas = [desc[0] for desc in cursor.description]
        return [dict(zip(colunas, row)) for row in cursor.fetchall()]
    finally:
        cursor.close()
        conexao.close()


def obter_instrutor(id_instrutor: int) -> Optional[Dict[str, Any]]:
    """Busca um instrutor pelo ID."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM instrutores WHERE id = %s", (id_instrutor,))
        row = cursor.fetchone()
        if row:
            colunas = [desc[0] for desc in cursor.description]
            return dict(zip(colunas, row))
        return None
    finally:
        cursor.close()
        conexao.close()


def cadastrar_instrutor(dados: Dict[str, Any]) -> Dict[str, Any]:
    """Insere um novo instrutor no banco e retorna o registro com ID."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO instrutores (nome, especialidade, data_contratacao)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (dados['nome'], dados.get('especialidade', ''), dados['data_contratacao']))
        novo_id = cursor.fetchone()[0]
        conexao.commit()
        dados['id'] = novo_id
        return dados
    finally:
        cursor.close()
        conexao.close()


def remover_instrutor(id_instrutor: int) -> bool:
    """Remove um instrutor pelo ID. Retorna True se removido."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM instrutores WHERE id = %s", (id_instrutor,))
        conexao.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conexao.close()