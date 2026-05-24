"""
Rotas da API de Histórico (Pilha LIFO).
Prefix: /api/historico
"""

from fastapi import APIRouter, HTTPException
from modulos.historico import pop_acao, peek_acao, listar_acoes
from modulos import alunos

router = APIRouter(prefix="/api/historico", tags=["Histórico"])


@router.post("/desfazer")
def desfazer():
    """
    Desfaz a última ação registrada (pop na pilha).
    Para 'exclusao_aluno': recadastra o aluno no banco e na lista em memória.
    """
    acao = pop_acao()
    if not acao:
        raise HTTPException(status_code=404, detail="Nenhuma ação para desfazer")

    tipo = acao.get("tipo_acao")
    dados = acao.get("dados_anteriores", {})

    if tipo == "exclusao_aluno":
        # Remove campos que seriam regenerados (id, plano_nome, plano_valor)
        restaurar = {
            "nome": dados.get("nome"),
            "rgm": dados.get("rgm"),
            "plano_id": dados.get("plano_id"),
            "status_pagamento": dados.get("status_pagamento", "em_dia"),
            "data_matricula": dados.get("data_matricula"),
        }
        try:
            aluno_restaurado = alunos.cadastrar_aluno(restaurar)
            return {
                "mensagem": "Ação desfeita — aluno recadastrado com sucesso",
                "acao": acao,
                "aluno_restaurado": aluno_restaurado
            }
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Ação desempilhada, mas falhou ao recadastrar aluno: {str(e)}"
            )

    # Para outros tipos de ação (extensível no futuro)
    return {"mensagem": "Ação desfeita (sem reversão automática para este tipo)", "acao": acao}


@router.get("/topo")
def topo():
    """Retorna a ação no topo da pilha sem remover."""
    acao = peek_acao()
    if not acao:
        raise HTTPException(status_code=404, detail="Histórico vazio")
    return acao


@router.get("/listar")
def listar():
    """Retorna todas as ações do histórico."""
    return listar_acoes()
