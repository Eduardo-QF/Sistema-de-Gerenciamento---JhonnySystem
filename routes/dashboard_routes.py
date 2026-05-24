"""
Rotas do Dashboard de telemetria.
Prefix: /api/dashboard
"""

from fastapi import APIRouter
from modulos import alunos, fila_servico, historico, metricas
from database import obter_conexao

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


def _contagem_por_plano():
    """Conta alunos agrupados por plano direto no banco."""
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("""
            SELECT p.id, p.nome, p.valor, COUNT(a.id) AS total_alunos
            FROM planos p
            LEFT JOIN alunos a ON a.plano_id = p.id
            GROUP BY p.id, p.nome, p.valor
            ORDER BY p.nome
        """)
        colunas = [desc[0] for desc in cursor.description]
        planos = [dict(zip(colunas, row)) for row in cursor.fetchall()]

        # Conta alunos sem plano
        cursor.execute("SELECT COUNT(*) FROM alunos WHERE plano_id IS NULL")
        sem_plano = cursor.fetchone()[0]

        return {"planos": planos, "sem_plano": sem_plano}
    finally:
        cursor.close()
        conexao.close()


@router.get("/metricas")
def metricas_dashboard():
    """Retorna métricas consolidadas, alertas e distribuição por plano."""
    total_alunos = alunos._lista_alunos.tamanho()
    tam_fila = fila_servico.tamanho_fila()
    max_fila = metricas.tamanho_maximo_fila
    tempo_medio = fila_servico.tempo_medio_espera()

    # Contagem por plano
    distrib = _contagem_por_plano()

    # Alertas
    fila_critica = tam_fila > 50
    ordenacao_lenta = metricas.ultimo_bubble_sort_ms > 500
    performance_otima = (
        metricas.ultimo_bubble_sort_ms > 0 and
        metricas.ultimo_bubble_sort_ms >= 10 * metricas.ultimo_merge_sort_ms
    )

    return {
        "fila": {
            "tamanho_atual": tam_fila,
            "tamanho_maximo_registrado": max_fila,
            "tempo_medio_espera_segundos": round(tempo_medio, 2)
        },
        "lista": {
            "total_alunos": total_alunos,
            "ultimo_bubble_sort_ms": metricas.ultimo_bubble_sort_ms,
            "ultimo_merge_sort_ms": metricas.ultimo_merge_sort_ms,
            "ultima_busca_ms": metricas.ultima_busca_ms
        },
        "pilha": {
            "profundidade_atual": historico.profundidade_historico(),
            "ultimo_push_ms": metricas.ultimo_push_ms,
            "ultimo_pop_ms": metricas.ultimo_pop_ms
        },
        "planos": distrib,
        "alertas": [
            {"tipo": "fila_critica", "ativo": fila_critica},
            {"tipo": "ordenacao_lenta", "ativo": ordenacao_lenta},
            {"tipo": "performance_otima", "ativo": performance_otima}
        ]
    }
