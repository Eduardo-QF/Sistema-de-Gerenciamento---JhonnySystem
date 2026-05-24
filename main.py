"""
JhonnySystem — Sistema de Gestão de Academia
Disciplina: Estruturas de Dados I — Ciência da Computação (Braz Cubas)
Arquivo principal que inicializa o servidor FastAPI, registra rotas,
configura CORS e monta arquivos estáticos.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

# Importa o módulo de banco de dados para criar tabelas na inicialização
from database import criar_tabelas
# Importa o módulo de alunos para carregar dados na memória
from modulos.alunos import carregar_alunos_do_banco

# Importa todos os routers
from routes import alunos_routes, instrutores_routes, funcionarios_routes
from routes import planos_routes, turmas_routes, fila_routes, pilha_routes, dashboard_routes

# Cria a aplicação FastAPI
app = FastAPI(
    title="JhonnySystem API",
    description="API do Sistema de Gestão de Academia - Estruturas de Dados I",
    version="1.0.0"
)

# Configura CORS para permitir requisições do front-end (origem qualquer durante desenvolvimento)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registra todos os routers com prefixos via APIRouter
app.include_router(alunos_routes.router)
app.include_router(instrutores_routes.router)
app.include_router(funcionarios_routes.router)
app.include_router(planos_routes.router)
app.include_router(turmas_routes.router)
app.include_router(fila_routes.router)
app.include_router(pilha_routes.router)      # histórico
app.include_router(dashboard_routes.router)


@app.on_event("startup")
def on_startup():
    """
    Executado quando o servidor inicia.
    Garante que as tabelas existam e carrega os alunos para a lista encadeada.
    """
    criar_tabelas()
    carregar_alunos_do_banco()
    print("JhonnySystem iniciado. Tabelas OK, alunos carregados na memória.")


# Monta o diretório static para servir o front-end
# O caminho do diretório é relativo à execução (jhonnysystem/static)
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")