/**
 * JhonnySystem — Front-end em JavaScript puro
 * =============================================
 * Consome a API REST (FastAPI) com fetch().
 * Nenhum formulário recarrega a página (preventDefault).
 * Compatível com todas as páginas HTML do sistema.
 */

/* ---------- CONSTANTES ---------- */
const API_BASE = '/api';

/* ---------- FUNÇÕES GENÉRICAS DE API ---------- */
async function fetchApi(url, options = {}) {
  try {
    const response = await fetch(url, {
      headers: { 'Content-Type': 'application/json' },
      ...options
    });
    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Erro ${response.status}`);
    }
    if (response.status === 204) return null;
    return await response.json();
  } catch (error) {
    console.error('API Error:', error);
    throw error;
  }
}

/* ---------- UTILITÁRIOS ---------- */
function criarBadge(status) {
  const cls   = status === 'em_dia' ? 'em_dia' : status === 'pendente' ? 'pendente' : 'inadimplente';
  const label = status === 'em_dia' ? 'Em dia'  : status === 'pendente' ? 'Pendente' : 'Inadimplente';
  return `<span class="badge ${cls}">${label}</span>`;
}

/** Atualiza o texto de um elemento com animação de pulse */
function setMetrica(el, valor) {
  if (!el) return;
  if (el.textContent === String(valor)) return; // sem mudança, sem flash
  el.classList.remove('updating');
  // forçar reflow para reiniciar animação
  void el.offsetWidth;
  el.textContent = valor;
  el.classList.add('updating');
}

/* ================================================================
   MÓDULO: ALUNOS (alunos.html)
   ================================================================ */
function initAlunosPage() {
  const tabelaBody     = document.getElementById('alunos-tbody');
  const form           = document.getElementById('form-aluno');
  const buscaInput     = document.getElementById('busca-aluno');
  const btnBuscar      = document.getElementById('btn-buscar');
  const btnOrdenarBubble = document.getElementById('btn-ordenar-bubble');
  const btnOrdenarMerge  = document.getElementById('btn-ordenar-merge');
  const selectCriterio   = document.getElementById('criterio-ordenacao');
  const dataInput        = document.getElementById('aluno-data');

  if (!tabelaBody) return;

  // Define data máxima = hoje no campo de matrícula
  if (dataInput) {
    dataInput.max = new Date().toISOString().split('T')[0];
  }

  function renderAlunos(alunos) {
    if (!alunos || alunos.length === 0) {
      tabelaBody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:2rem;">Nenhum aluno cadastrado.</td></tr>';
      return;
    }
    tabelaBody.innerHTML = alunos.map(a => `
      <tr>
        <td>${a.id}</td>
        <td><strong style="color:var(--text-primary);">${a.nome}</strong></td>
        <td style="color:var(--text-secondary);font-family:monospace;">${a.rgm}</td>
        <td style="color:var(--text-secondary);">${a.plano_nome || '—'}</td>
        <td>${criarBadge(a.status_pagamento)}</td>
        <td>
          <button class="btn btn-danger btn-sm" onclick="removerAluno(${a.id})">Remover</button>
        </td>
      </tr>
    `).join('');
  }

  async function carregarAlunos() {
    try {
      const alunos = await fetchApi(`${API_BASE}/alunos/`);
      renderAlunos(alunos);
    } catch (err) {
      tabelaBody.innerHTML = `<tr><td colspan="6" style="color:var(--accent-red);text-align:center;padding:2rem;">Erro ao carregar alunos.</td></tr>`;
    }
  }
  window.carregarAlunos = carregarAlunos;

  /* CADASTRAR */
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const nome             = document.getElementById('aluno-nome').value.trim();
      const rgm              = document.getElementById('aluno-rgm').value.trim();
      const plano_id         = document.getElementById('aluno-plano').value || null;
      const status_pagamento = document.getElementById('aluno-status').value;
      const data_matricula   = dataInput ? dataInput.value : new Date().toISOString().split('T')[0];

      if (!nome || !rgm) { alert('Nome e RGM são obrigatórios.'); return; }
      if (rgm.length > 8) { alert('RGM deve ter no máximo 8 caracteres.'); return; }
      if (rgm.includes(' ')) { alert('RGM não pode conter espaços.'); return; }

      try {
        await fetchApi(`${API_BASE}/alunos/`, {
          method: 'POST',
          body: JSON.stringify({
            nome,
            rgm,
            plano_id: plano_id ? parseInt(plano_id) : null,
            status_pagamento,
            data_matricula: data_matricula || new Date().toISOString().split('T')[0]
          })
        });
        form.reset();
        if (dataInput) dataInput.max = new Date().toISOString().split('T')[0];
        carregarAlunos();
      } catch (err) {
        alert('Erro ao cadastrar: ' + err.message);
      }
    });
  }

  /* REMOVER */
  window.removerAluno = async function(id) {
    if (!confirm('Tem certeza que deseja remover este aluno?')) return;
    try {
      await fetchApi(`${API_BASE}/alunos/${id}`, { method: 'DELETE' });
      carregarAlunos();
    } catch (err) {
      alert('Erro ao remover: ' + err.message);
    }
  };

  /* BUSCAR — rota fixa /buscar antes de /{id} */
  if (btnBuscar && buscaInput) {
    btnBuscar.addEventListener('click', async () => {
      const q = buscaInput.value.trim();
      if (!q) { carregarAlunos(); return; }
      try {
        const alunos = await fetchApi(`${API_BASE}/alunos/buscar?q=${encodeURIComponent(q)}`);
        renderAlunos(alunos);
      } catch (err) {
        alert('Erro na busca: ' + err.message);
      }
    });

    buscaInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') btnBuscar.click();
    });
  }

  /* ORDENAR — rota fixa /ordenar antes de /{id} */
  async function ordenar(algoritmo) {
    const criterio = selectCriterio ? selectCriterio.value : 'nome';
    try {
      const resultado = await fetchApi(`${API_BASE}/alunos/ordenar?criterio=${criterio}&algoritmo=${algoritmo}`);
      renderAlunos(resultado.dados);
      alert(`Ordenado com ${resultado.algoritmo} em ${resultado.tempo_ms} ms`);
    } catch (err) {
      alert('Erro ao ordenar: ' + err.message);
    }
  }

  if (btnOrdenarBubble) btnOrdenarBubble.addEventListener('click', () => ordenar('bubble'));
  if (btnOrdenarMerge)  btnOrdenarMerge.addEventListener('click',  () => ordenar('merge'));

  /* PLANOS — back-end sempre retorna os 3 padrões mesmo sem banco (fallback em memória) */
  async function carregarPlanosSelect() {
    const select = document.getElementById('aluno-plano');
    if (!select) return;
    try {
      const planos = await fetchApi(`${API_BASE}/planos/`);
      if (planos && planos.length > 0) {
        const fmt = (v) => parseFloat(String(v).replace(',', '.')).toFixed(2);
        select.innerHTML = '<option value="">— Nenhum —</option>' +
          planos.map(p => `<option value="${p.id}">${p.nome} — R$ ${fmt(p.valor)}</option>`).join('');
        return;
      }
    } catch (e) { /* cai no fallback abaixo */ }
    // Fallback local espelhando PLANOS_PADRAO do back-end
    select.innerHTML = `
      <option value="">— Nenhum —</option>
      <option value="1">Básico — R$ 79.90</option>
      <option value="2">Intermediário — R$ 129.90</option>
      <option value="3">Avançado — R$ 199.90</option>
    `;
  }

  carregarPlanosSelect();
  carregarAlunos();
}

/* ================================================================
   MÓDULO: FILA (fila.html)
   ================================================================ */
function initFilaPage() {
  const listaFila    = document.getElementById('fila-lista');
  const btnEntrar    = document.getElementById('btn-entrar-fila');
  const btnAtender   = document.getElementById('btn-atender');
  const inputNome    = document.getElementById('fila-nome');
  const inputServico = document.getElementById('fila-servico');
  const inputIdAluno = document.getElementById('fila-id-aluno');

  if (!listaFila) return;

  async function atualizarFila() {
    try {
      const itens = await fetchApi(`${API_BASE}/fila/listar`);
      if (!itens || itens.length === 0) {
        listaFila.innerHTML = '<li class="fila-item" style="justify-content:center;color:var(--text-muted);">Fila vazia</li>';
      } else {
        listaFila.innerHTML = itens.map((item, index) => `
          <li class="fila-item ${index === 0 ? 'proximo' : ''}">
            <span>
              <strong style="color:var(--blue);">#${index + 1}</strong>
              <strong style="margin-left:0.5rem;">${item.nome_aluno}</strong>
              <span style="color:var(--text-muted);"> (Aluno ID: ${item.id_aluno})</span>
            </span>
            <span style="color:var(--text-secondary);">${item.servico}</span>
            <small style="color:var(--text-muted);">
              Chamado: ${new Date(item.horario_chamado || item.horario_entrada).toLocaleTimeString('pt-BR')}
            </small>
            ${index === 0 ? '<span class="badge em_dia">Próximo</span>' : ''}
          </li>
        `).join('');
      }
    } catch (err) {
      listaFila.innerHTML = '<li class="fila-item" style="color:var(--accent-red);">Erro ao carregar fila.</li>';
    }
  }

  if (btnEntrar && inputNome && inputServico && inputIdAluno) {
    btnEntrar.addEventListener('click', async (e) => {
      e.preventDefault();
      const nome    = inputNome.value.trim();
      const servico = inputServico.value.trim();
      const id      = parseInt(inputIdAluno.value);
      if (!nome || !servico || !id) { alert('Preencha todos os campos'); return; }
      try {
        await fetchApi(`${API_BASE}/fila/entrar`, {
          method: 'POST',
          body: JSON.stringify({ id_aluno: id, nome_aluno: nome, servico })
        });
        inputNome.value = '';
        inputServico.value = '';
        inputIdAluno.value = '';
        atualizarFila();
      } catch (err) {
        alert('Erro ao entrar na fila: ' + err.message);
      }
    });
  }

  if (btnAtender) {
    btnAtender.addEventListener('click', async () => {
      try {
        const atendido = await fetchApi(`${API_BASE}/fila/atender`, { method: 'DELETE' });
        alert(`Atendido: ${atendido.nome_aluno} — ${atendido.servico}`);
        atualizarFila();
      } catch (err) {
        alert('Erro ao atender: ' + err.message);
      }
    });
  }

  atualizarFila();
}

/* ================================================================
   MÓDULO: HISTÓRICO (historico.html)
   ================================================================ */
function initHistoricoPage() {
  const listaHist  = document.getElementById('historico-lista');
  const btnDesfazer = document.getElementById('btn-desfazer');
  const btnTopo    = document.getElementById('btn-ver-topo');

  if (!listaHist) return;

  async function atualizarHistorico() {
    try {
      const acoes = await fetchApi(`${API_BASE}/historico/listar`);
      if (!acoes || acoes.length === 0) {
        listaHist.innerHTML = '<li style="color:var(--text-muted);text-align:center;padding:1rem;">Nenhuma ação registrada.</li>';
      } else {
        listaHist.innerHTML = acoes.map((a) => `
          <li>
            <strong>${a.tipo_acao}</strong>
            <span style="color:var(--text-muted);margin-left:0.5rem;">em ${new Date(a.timestamp).toLocaleString('pt-BR')}</span>
            <pre>${JSON.stringify(a.dados_anteriores, null, 2)}</pre>
          </li>
        `).join('');
      }
    } catch (err) {
      listaHist.innerHTML = '<li style="color:var(--accent-red);">Erro ao carregar histórico.</li>';
    }
  }

  if (btnDesfazer) {
    btnDesfazer.addEventListener('click', async () => {
      try {
        const resultado = await fetchApi(`${API_BASE}/historico/desfazer`, { method: 'POST' });
        const tipo = resultado.acao?.tipo_acao || '';
        if (tipo === 'exclusao_aluno' && resultado.aluno_restaurado) {
          alert(`↩ Ação desfeita!\nAluno "${resultado.aluno_restaurado.nome}" (RGM: ${resultado.aluno_restaurado.rgm}) foi recadastrado com sucesso.`);
          // Recarrega lista de alunos se estiver na página de alunos
          if (typeof window.carregarAlunos === 'function') window.carregarAlunos();
        } else {
          alert('↩ Ação desfeita: ' + (resultado.mensagem || 'OK'));
        }
        atualizarHistorico();
      } catch (err) {
        alert('Erro ao desfazer: ' + err.message);
      }
    });
  }

  if (btnTopo) {
    btnTopo.addEventListener('click', async () => {
      try {
        const topo = await fetchApi(`${API_BASE}/historico/topo`);
        alert(`👁 Topo da pilha:\n${topo.tipo_acao}\nem ${new Date(topo.timestamp).toLocaleString('pt-BR')}`);
      } catch (err) {
        alert('Histórico vazio');
      }
    });
  }

  atualizarHistorico();
}

/* ================================================================
   MÓDULO: DASHBOARD (dashboard.html)
   ================================================================ */
function initDashboardPage() {
  const cardFilaTamanho  = document.getElementById('metrica-fila-tamanho');
  const cardFilaMax      = document.getElementById('metrica-fila-max');
  const cardEspera       = document.getElementById('metrica-espera');
  const cardTotalAlunos  = document.getElementById('metrica-total-alunos');
  const cardBubble       = document.getElementById('metrica-bubble');
  const cardMerge        = document.getElementById('metrica-merge');
  const cardProfundidade = document.getElementById('metrica-profundidade');
  const alertasDiv       = document.getElementById('alertas');
  const planosGrid       = document.getElementById('planos-grid');

  if (!cardFilaTamanho) return;

  // Cores por tipo de plano
  const COR_PLANO = {
    'básico':        { cor: '#29b6f6', icone: '🥉' },
    'basico':        { cor: '#29b6f6', icone: '🥉' },
    'intermediário': { cor: '#00e5a0', icone: '🥈' },
    'intermediario': { cor: '#00e5a0', icone: '🥈' },
    'avançado':      { cor: '#ffd740', icone: '🥇' },
    'avancado':      { cor: '#ffd740', icone: '🥇' },
  };

  function chaveNome(nome) {
    return (nome || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function renderPlanosGrid(dadosPlanos, totalAlunos) {
    if (!planosGrid) return;
    const planos = dadosPlanos.planos || [];
    const semPlano = dadosPlanos.sem_plano || 0;
    const total = totalAlunos || 1; // evita divisão por zero

    const cards = planos.map(p => {
      const chave = chaveNome(p.nome);
      const { cor, icone } = COR_PLANO[chave] || { cor: '#7a9bbf', icone: '📋' };
      const pct = total > 0 ? Math.round((p.total_alunos / total) * 100) : 0;
      return `
        <div style="
          background: #0a1628;
          border: 1px solid ${cor}44;
          border-radius: 14px;
          padding: 1.25rem 1.5rem;
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
          box-shadow: 0 0 20px ${cor}11;
          transition: border-color 0.2s;
        ">
          <div style="display:flex;align-items:center;gap:0.5rem;">
            <span style="font-size:1.4rem;">${icone}</span>
            <span style="font-family:'Syne',sans-serif;font-weight:700;color:${cor};font-size:1rem;">
              ${p.nome}
            </span>
          </div>
          <div style="font-size:2rem;font-weight:800;color:#e8f4fd;font-family:'Syne',sans-serif;line-height:1;">
            ${p.total_alunos}
          </div>
          <div style="color:#7a9bbf;font-size:0.78rem;">
            aluno${p.total_alunos !== 1 ? 's' : ''} cadastrado${p.total_alunos !== 1 ? 's' : ''}
          </div>
          <div style="margin-top:0.4rem;">
            <div style="height:4px;background:#0e1e35;border-radius:99px;overflow:hidden;">
              <div style="height:100%;width:${pct}%;background:${cor};border-radius:99px;transition:width 0.5s;"></div>
            </div>
            <div style="color:#3d5a78;font-size:0.72rem;margin-top:0.3rem;">${pct}% do total</div>
          </div>
          <div style="color:#3d5a78;font-size:0.75rem;border-top:1px solid rgba(255,255,255,0.05);padding-top:0.5rem;margin-top:0.25rem;">
            R$ ${parseFloat(p.valor).toFixed(2)} / mês
          </div>
        </div>
      `;
    });

    // Card de sem plano
    if (semPlano > 0) {
      const pct = total > 0 ? Math.round((semPlano / total) * 100) : 0;
      cards.push(`
        <div style="
          background: #0a1628;
          border: 1px solid rgba(255,255,255,0.07);
          border-radius: 14px;
          padding: 1.25rem 1.5rem;
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
          opacity: 0.7;
        ">
          <div style="display:flex;align-items:center;gap:0.5rem;">
            <span style="font-size:1.4rem;">⚪</span>
            <span style="font-family:'Syne',sans-serif;font-weight:700;color:#7a9bbf;font-size:1rem;">
              Sem plano
            </span>
          </div>
          <div style="font-size:2rem;font-weight:800;color:#e8f4fd;font-family:'Syne',sans-serif;line-height:1;">
            ${semPlano}
          </div>
          <div style="color:#7a9bbf;font-size:0.78rem;">
            aluno${semPlano !== 1 ? 's' : ''} sem plano
          </div>
          <div style="margin-top:0.4rem;">
            <div style="height:4px;background:#0e1e35;border-radius:99px;overflow:hidden;">
              <div style="height:100%;width:${pct}%;background:#3d5a78;border-radius:99px;"></div>
            </div>
            <div style="color:#3d5a78;font-size:0.72rem;margin-top:0.3rem;">${pct}% do total</div>
          </div>
        </div>
      `);
    }

    planosGrid.innerHTML = cards.length > 0
      ? cards.join('')
      : '<div style="color:var(--text-muted);text-align:center;padding:2rem;grid-column:1/-1;">Nenhum plano cadastrado.</div>';
  }

  async function atualizarMetricas() {
    try {
      const m = await fetchApi(`${API_BASE}/dashboard/metricas`);

      setMetrica(cardFilaTamanho,  m.fila.tamanho_atual);
      setMetrica(cardFilaMax,      m.fila.tamanho_maximo_registrado);
      setMetrica(cardEspera,       m.fila.tempo_medio_espera_segundos.toFixed(1) + 's');
      setMetrica(cardTotalAlunos,  m.lista.total_alunos);
      setMetrica(cardBubble,       m.lista.ultimo_bubble_sort_ms.toFixed(1) + ' ms');
      setMetrica(cardMerge,        m.lista.ultimo_merge_sort_ms.toFixed(1) + ' ms');
      setMetrica(cardProfundidade, m.pilha.profundidade_atual);

      if (alertasDiv) {
        alertasDiv.innerHTML = m.alertas.map(a => {
          let classe = 'ok';
          if (a.tipo === 'fila_critica'    && a.ativo) classe = 'critico';
          if (a.tipo === 'ordenacao_lenta' && a.ativo) classe = 'atencao';
          const label = a.tipo.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
          return `<div class="alerta ${classe}">${label} — ${a.ativo ? 'Ativo' : 'Normal'}</div>`;
        }).join('');
      }

      // Renderiza módulo de planos
      if (m.planos) {
        renderPlanosGrid(m.planos, m.lista.total_alunos);
      }

    } catch (err) {
      console.error('Erro métricas:', err);
    }
  }

  atualizarMetricas();
  setInterval(atualizarMetricas, 5000);
}

/* ================================================================
   MÓDULO: INDEX (index.html)
   ================================================================ */
function initIndexPage() {
  const resumoFila    = document.getElementById('resumo-fila');
  const resumoAlunos  = document.getElementById('resumo-alunos');
  const resumoAlertas = document.getElementById('resumo-alertas');

  if (!resumoFila && !resumoAlunos) return;

  async function atualizarResumo() {
    try {
      const m = await fetchApi(`${API_BASE}/dashboard/metricas`);
      if (resumoFila)    resumoFila.textContent    = `${m.fila.tamanho_atual} pessoas na fila (máx ${m.fila.tamanho_maximo_registrado})`;
      if (resumoAlunos)  resumoAlunos.textContent  = `${m.lista.total_alunos} alunos cadastrados`;
      if (resumoAlertas) {
        const ativos = m.alertas.filter(a => a.ativo).map(a => a.tipo.replace(/_/g, ' ')).join(', ');
        resumoAlertas.textContent = ativos ? `Alertas: ${ativos}` : 'Nenhum alerta ativo';
        resumoAlertas.className   = 'alerta ' + (ativos ? 'atencao' : 'ok');
      }
    } catch (e) { /* silencioso */ }
  }

  atualizarResumo();
  setInterval(atualizarResumo, 10000);
}

/* ================================================================
   INICIALIZAÇÃO GERAL
   ================================================================ */
document.addEventListener('DOMContentLoaded', () => {
  initAlunosPage();
  initFilaPage();
  initHistoricoPage();
  initDashboardPage();
  initIndexPage();

  // Marca link ativo na navegação com base na URL atual
  const currentPath = window.location.pathname.replace(/\/$/, '') || '/index.html';
  document.querySelectorAll('.nav-links a').forEach(link => {
    const href = link.getAttribute('href').replace(/\/$/, '');
    if (href === currentPath || (currentPath === '' && href === '/index.html')) {
      link.classList.add('active');
    }
  });
});