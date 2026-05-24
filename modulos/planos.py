"""
Módulo de negócio para gestão de planos de mensalidade.
CRUD direto no PostgreSQL com fallback em memória para os 3 planos fixos.
"""

from typing import List, Dict, Any, Optional

# Planos fixos do sistema — sempre disponíveis mesmo sem banco
PLANOS_PADRAO: List[Dict[str, Any]] = [
    {"id": 1, "nome": "Básico",         "valor": 79.90,  "duracao_meses": 1},
    {"id": 2, "nome": "Intermediário",  "valor": 129.90, "duracao_meses": 1},
    {"id": 3, "nome": "Avançado",       "valor": 199.90, "duracao_meses": 1},
]


def _tentar_conexao():
    """Tenta obter conexão com o banco. Retorna None se falhar."""
    try:
        from database import obter_conexao
        return obter_conexao()
    except Exception:
        return None


def listar_planos() -> List[Dict[str, Any]]:
    """Retorna todos os planos. Se o banco falhar, retorna os planos padrão em memória."""
    conexao = _tentar_conexao()
    if not conexao:
        return PLANOS_PADRAO

    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM planos ORDER BY nome")
        colunas = [desc[0] for desc in cursor.description]
        resultado = [dict(zip(colunas, row)) for row in cursor.fetchall()]
        # Se tabela estiver vazia, retorna os planos padrão
        return resultado if resultado else PLANOS_PADRAO
    except Exception:
        return PLANOS_PADRAO
    finally:
        try:
            cursor.close()
            conexao.close()
        except Exception:
            pass


def obter_plano(id_plano: int) -> Optional[Dict[str, Any]]:
    """Busca um plano pelo ID. Fallback: busca nos planos padrão."""
    conexao = _tentar_conexao()
    if not conexao:
        return next((p for p in PLANOS_PADRAO if p["id"] == id_plano), None)

    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM planos WHERE id = %s", (id_plano,))
        row = cursor.fetchone()
        if row:
            colunas = [desc[0] for desc in cursor.description]
            return dict(zip(colunas, row))
        # Não achou no banco, tenta nos padrões
        return next((p for p in PLANOS_PADRAO if p["id"] == id_plano), None)
    except Exception:
        return next((p for p in PLANOS_PADRAO if p["id"] == id_plano), None)
    finally:
        try:
            cursor.close()
            conexao.close()
        except Exception:
            pass


def cadastrar_plano(dados: Dict[str, Any]) -> Dict[str, Any]:
    """Insere um novo plano no banco e retorna o registro com ID."""
    from database import obter_conexao
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO planos (nome, valor, duracao_meses)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (dados['nome'], dados['valor'], dados['duracao_meses']))
        novo_id = cursor.fetchone()[0]
        conexao.commit()
        dados['id'] = novo_id
        return dados
    finally:
        cursor.close()
        conexao.close()


def remover_plano(id_plano: int) -> bool:
    """Remove um plano pelo ID. Retorna True se removido."""
    from database import obter_conexao
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM planos WHERE id = %s", (id_plano,))
        conexao.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conexao.close()
