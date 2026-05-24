"""
Rotas da API de Fila de atendimento.
Prefix: /api/fila
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from modulos import fila_servico

router = APIRouter(prefix="/api/fila", tags=["Fila"])


class EntrarFila(BaseModel):
    id_aluno: int
    nome_aluno: str = Field(..., min_length=2)
    servico: str = Field(..., min_length=2)


@router.post("/entrar", status_code=201)
def entrar(dados: EntrarFila):
    """Adiciona um aluno à fila."""
    item = fila_servico.entrar_na_fila(dados.id_aluno, dados.nome_aluno, dados.servico)
    return item


@router.get("/proximo")
def proximo():
    """Retorna o próximo da fila sem remover."""
    item = fila_servico.proximo_sem_remover()
    if not item:
        raise HTTPException(status_code=404, detail="Fila vazia")
    return item


@router.delete("/atender")
def atender():
    """Remove e retorna o próximo da fila (atendimento)."""
    item = fila_servico.chamar_proximo()
    if not item:
        raise HTTPException(status_code=404, detail="Fila vazia")
    return item


@router.get("/listar")
def listar():
    """Lista todos os itens da fila."""
    return fila_servico.listar_fila()
