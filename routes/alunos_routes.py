"""
Rotas da API de Alunos.
Prefix: /api/alunos
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, validator
from typing import Optional, Literal
from datetime import date
import time

from modulos import alunos, ordenacao, metricas
from modulos.historico import push_acao

router = APIRouter(prefix="/api/alunos", tags=["Alunos"])


class AlunoCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    # RGM: apenas caracteres sem espaço, máximo 8 dígitos
    rgm: str = Field(..., pattern=r'^\S+$', min_length=1, max_length=8)
    plano_id: Optional[int] = None
    # Plano de texto para validação front (Básico / Intermediário / Avançado)
    status_pagamento: Optional[Literal["em_dia", "pendente", "inadimplente"]] = "em_dia"
    data_matricula: Optional[str] = None  # formato YYYY-MM-DD

    @validator("data_matricula", pre=True, always=True)
    def validar_data(cls, v):
        if not v:
            return date.today().isoformat()
        try:
            d = date.fromisoformat(v)
        except ValueError:
            raise ValueError("data_matricula deve estar no formato YYYY-MM-DD")
        if d > date.today():
            raise ValueError("data_matricula não pode ser futura")
        return v


# IMPORTANTE: rotas específicas ANTES de /{aluno_id} para evitar conflito de rota

@router.get("/buscar")
def buscar(q: str = Query(..., min_length=1)):
    """Busca alunos por nome ou RGM (contendo a string)."""
    inicio = time.perf_counter()
    resultado = alunos.buscar_alunos(q)
    fim = time.perf_counter()
    metricas.registrar_busca((fim - inicio) * 1000)
    return resultado


@router.get("/ordenar")
def ordenar(criterio: str = Query("nome", pattern="^(nome|rgm|debito)$"),
            algoritmo: str = Query("merge", pattern="^(bubble|merge)$")):
    """Ordena a lista de alunos e retorna métricas de desempenho."""
    lista = alunos.listar_alunos()
    if not lista:
        return {"dados": [], "tempo_ms": 0, "algoritmo": "N/A", "total": 0}
    if algoritmo == "bubble":
        resultado = ordenacao.bubble_sort(lista, criterio)
        metricas.registrar_ordenacao(
            bubble_ms=resultado["tempo_ms"],
            merge_ms=metricas.ultimo_merge_sort_ms
        )
    else:
        resultado = ordenacao.merge_sort(lista, criterio)
        metricas.registrar_ordenacao(
            bubble_ms=metricas.ultimo_bubble_sort_ms,
            merge_ms=resultado["tempo_ms"]
        )
    return resultado


@router.get("/")
def listar():
    """Retorna todos os alunos da lista encadeada."""
    return alunos.listar_alunos()


@router.post("/", status_code=201)
def cadastrar(dados: AlunoCreate):
    """Cadastra um novo aluno."""
    dados_dict = dados.dict()
    try:
        novo = alunos.cadastrar_aluno(dados_dict)
        return novo
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao cadastrar: {str(e)}")


@router.get("/{aluno_id}")
def obter(aluno_id: int):
    """Busca aluno por ID."""
    aluno = alunos.buscar_aluno_por_id(aluno_id)
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    return aluno


@router.delete("/{aluno_id}")
def remover(aluno_id: int):
    """Remove um aluno (registra ação na pilha antes de excluir)."""
    aluno_existente = alunos.buscar_aluno_por_id(aluno_id)
    if not aluno_existente:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    push_acao("exclusao_aluno", aluno_existente)
    removido = alunos.remover_aluno(aluno_id)
    return {"mensagem": "Aluno removido com sucesso", "aluno": removido}