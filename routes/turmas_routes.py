"""
Rotas da API de Turmas.
Prefix: /api/turmas
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from modulos import turmas

router = APIRouter(prefix="/api/turmas", tags=["Turmas"])


class TurmaCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    horario: str = Field(..., min_length=2, max_length=50)
    instrutor_id: int = None
    capacidade_maxima: int = Field(20, ge=1)


@router.get("/")
def listar():
    """Lista todas as turmas."""
    return turmas.listar_turmas()


@router.post("/", status_code=201)
def cadastrar(dados: TurmaCreate):
    """Cadastra uma nova turma."""
    try:
        return turmas.cadastrar_turma(dados.dict())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{turma_id}")
def obter(turma_id: int):
    """Busca turma por ID."""
    turma = turmas.obter_turma(turma_id)
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada")
    return turma


@router.delete("/{turma_id}")
def remover(turma_id: int):
    """Remove uma turma."""
    if not turmas.remover_turma(turma_id):
        raise HTTPException(status_code=404, detail="Turma não encontrada")
    return {"mensagem": "Turma removida com sucesso"}


@router.post("/{turma_id}/alunos/{aluno_id}", status_code=201)
def adicionar_aluno(turma_id: int, aluno_id: int):
    """Aloca um aluno na turma."""
    if not turmas.adicionar_aluno_turma(turma_id, aluno_id):
        raise HTTPException(status_code=409, detail="Aluno já está na turma ou erro de integridade")
    return {"mensagem": "Aluno adicionado à turma"}


@router.get("/{turma_id}/alunos")
def alunos_da_turma(turma_id: int):
    """Lista alunos de uma turma."""
    # Verifica se a turma existe
    if not turmas.obter_turma(turma_id):
        raise HTTPException(status_code=404, detail="Turma não encontrada")
    return turmas.listar_alunos_turma(turma_id)
