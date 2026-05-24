"""
Módulo de negócio para gestão de funcionários.
Operações CRUD diretas no PostgreSQL.
"""

from typing import List, Dict, Any, Optional
from database import obter_conexao


def listar_funcionarios() -> List[Dict[str, Any]]:
    """Retorna todos os funcionários cadastrados."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM funcionarios ORDER BY nome")
        colunas = [desc[0] for desc in cursor.description]
        return [dict(zip(colunas, row)) for row in cursor.fetchall()]
    finally:
        cursor.close()
        conexao.close()


def obter_funcionario(id_funcionario: int) -> Optional[Dict[str, Any]]:
    """Busca um funcionário pelo ID."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM funcionarios WHERE id = %s", (id_funcionario,))
        row = cursor.fetchone()
        if row:
            colunas = [desc[0] for desc in cursor.description]
            return dict(zip(colunas, row))
        return None
    finally:
        cursor.close()
        conexao.close()


def cadastrar_funcionario(dados: Dict[str, Any]) -> Dict[str, Any]:
    """Insere um novo funcionário no banco e retorna o registro com ID."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO funcionarios (nome, cargo, data_admissao)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (dados['nome'], dados['cargo'], dados['data_admissao']))
        novo_id = cursor.fetchone()[0]
        conexao.commit()
        dados['id'] = novo_id
        return dados
    finally:
        cursor.close()
        conexao.close()


def remover_funcionario(id_funcionario: int) -> bool:
    """Remove um funcionário pelo ID. Retorna True se removido."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM funcionarios WHERE id = %s", (id_funcionario,))
        conexao.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conexao.close()