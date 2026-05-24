"""
Módulo de negócio para gestão de turmas e alocação de alunos.
Operações de CRUD e associação aluno-turma no PostgreSQL.
"""

from typing import List, Dict, Any, Optional
from database import obter_conexao


def listar_turmas() -> List[Dict[str, Any]]:
    """Retorna todas as turmas com nome do instrutor."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            SELECT t.*, i.nome AS instrutor_nome
            FROM turmas t
            LEFT JOIN instrutores i ON t.instrutor_id = i.id
            ORDER BY t.nome
        """)
        colunas = [desc[0] for desc in cursor.description]
        return [dict(zip(colunas, row)) for row in cursor.fetchall()]
    finally:
        cursor.close()
        conexao.close()


def obter_turma(id_turma: int) -> Optional[Dict[str, Any]]:
    """Busca uma turma pelo ID."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            SELECT t.*, i.nome AS instrutor_nome
            FROM turmas t
            LEFT JOIN instrutores i ON t.instrutor_id = i.id
            WHERE t.id = %s
        """, (id_turma,))
        row = cursor.fetchone()
        if row:
            colunas = [desc[0] for desc in cursor.description]
            return dict(zip(colunas, row))
        return None
    finally:
        cursor.close()
        conexao.close()


def cadastrar_turma(dados: Dict[str, Any]) -> Dict[str, Any]:
    """Insere uma nova turma e retorna o registro com ID."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO turmas (nome, horario, instrutor_id, capacidade_maxima)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (dados['nome'], dados['horario'], dados.get('instrutor_id'), dados.get('capacidade_maxima', 20)))
        novo_id = cursor.fetchone()[0]
        conexao.commit()
        dados['id'] = novo_id
        return dados
    finally:
        cursor.close()
        conexao.close()


def remover_turma(id_turma: int) -> bool:
    """Remove uma turma pelo ID. Retorna True se removida."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM turmas WHERE id = %s", (id_turma,))
        conexao.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conexao.close()


def adicionar_aluno_turma(turma_id: int, aluno_id: int) -> bool:
    """Associa um aluno a uma turma. Retorna True se inserido, False se já existir."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO aluno_turma (aluno_id, turma_id)
            VALUES (%s, %s)
        """, (aluno_id, turma_id))
        conexao.commit()
        return True
    except Exception:
        # Pode ser violação de chave única
        return False
    finally:
        cursor.close()
        conexao.close()


def listar_alunos_turma(turma_id: int) -> List[Dict[str, Any]]:
    """Lista alunos alocados em uma turma específica."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            SELECT a.id, a.nome, a.rgm
            FROM aluno_turma at
            JOIN alunos a ON at.aluno_id = a.id
            WHERE at.turma_id = %s
        """, (turma_id,))
        colunas = [desc[0] for desc in cursor.description]
        return [dict(zip(colunas, row)) for row in cursor.fetchall()]
    finally:
        cursor.close()
        conexao.close()