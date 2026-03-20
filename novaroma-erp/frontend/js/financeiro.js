/**
 * financeiro.js — Módulo Financeiro
 * Tabs: Contas a Pagar | Contas a Receber | Fluxo de Caixa | Bancos | Formas de Pagamento
 */

async function initFinanceiro() {
  ativarTab('tab-contas-pagar');
  await Promise.all([
    carregarContasPagar(),
    carregarContasReceber(),
    carregarBancosFinanceiro(),
    carregarFormasPagamento(),
  ]);
  bindFinanceiroEvents();
}

// --- Tabs ---
function ativarTab(tabId) {
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
  document.querySelector(`[data-tab="${tabId}"]`)?.classList.add('active');
  document.getElementById(tabId)?.classList.add('active');
  // Carrega fluxo de caixa sob demanda
  if (tabId === 'tab-fluxo') carregarFluxoCaixa();
}

// --- Contas a Pagar ---
async function carregarContasPagar(status = '') {
  try {
    let url = '/financeiro/contas-pagar?limit=200';
    if (status) url += `&status=${encodeURIComponent(status)}`;
    const data = await apiCall('GET', url);
    renderContasPagar(data);
  } catch (e) { /* */ }
}

function renderContasPagar(lista) {
  const tbody = document.getElementById('contas-pagar-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="7" class="table-empty">Nenhuma conta encontrada.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(c => `
    <tr>
      <td>${escapeHtml(c.fornecedor)}</td>
      <td>${escapeHtml(c.descricao || '—')}</td>
      <td>${formatDate(c.data_vencimento)}</td>
      <td>${formatCurrency(c.valor)}</td>
      <td><span class="badge badge-${c.status?.toLowerCase()}">${c.status}</span></td>
      <td>${c.data_pagamento ? formatDate(c.data_pagamento) : '—'}</td>
      <td>
        ${c.status === 'ABERTO' ? `<button class="btn btn-sm btn-success" onclick="baixarContaPagar(${c.id})">💰 Baixar</button>` : ''}
      </td>
    </tr>
  `).join('');
}

async function baixarContaPagar(id) {
  const dataPag = prompt('Data do pagamento (YYYY-MM-DD):', new Date().toISOString().slice(0, 10));
  if (!dataPag) return;
  try {
    await apiCall('PUT', `/financeiro/contas-pagar/${id}/baixa`, {
      data_pagamento: new Date(dataPag).toISOString()
    });
    showNotification('Pagamento registrado!', 'success');
    await carregarContasPagar();
  } catch (e) { /* */ }
}

// --- Contas a Receber ---
async function carregarContasReceber(status = '') {
  try {
    let url = '/financeiro/contas-receber?limit=200';
    if (status) url += `&status=${encodeURIComponent(status)}`;
    const data = await apiCall('GET', url);
    renderContasReceber(data);
  } catch (e) { /* */ }
}

function renderContasReceber(lista) {
  const tbody = document.getElementById('contas-receber-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="6" class="table-empty">Nenhuma conta encontrada.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(c => `
    <tr>
      <td>${c.cliente_id ? `Cliente #${c.cliente_id}` : '—'}</td>
      <td>${c.venda_id ? `Venda #${c.venda_id}` : '—'}</td>
      <td>${formatDate(c.data_vencimento)}</td>
      <td>${formatCurrency(c.valor)}</td>
      <td><span class="badge badge-${c.status?.toLowerCase()}">${c.status}</span></td>
      <td>
        ${c.status === 'ABERTO' ? `<button class="btn btn-sm btn-success" onclick="baixarContaReceber(${c.id})">💰 Receber</button>` : ''}
      </td>
    </tr>
  `).join('');
}

async function baixarContaReceber(id) {
  const dataRec = prompt('Data do recebimento (YYYY-MM-DD):', new Date().toISOString().slice(0, 10));
  if (!dataRec) return;
  try {
    await apiCall('PUT', `/financeiro/contas-receber/${id}/baixa`, {
      data_recebimento: new Date(dataRec).toISOString()
    });
    showNotification('Recebimento registrado!', 'success');
    await carregarContasReceber();
  } catch (e) { /* */ }
}

// --- Fluxo de Caixa ---
async function carregarFluxoCaixa() {
  const inicio = document.getElementById('fluxo-data-inicio')?.value || firstDayOfMonthISO();
  const fim = document.getElementById('fluxo-data-fim')?.value || todayISO();
  try {
    const data = await apiCall('GET', `/financeiro/fluxo-caixa?data_inicio=${inicio}T00:00:00&data_fim=${fim}T23:59:59`);
    renderFluxoCaixa(data);
  } catch (e) { /* */ }
}

function renderFluxoCaixa(lista) {
  const tbody = document.getElementById('fluxo-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="4" class="table-empty">Sem lançamentos no período.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(l => `
    <tr>
      <td>${formatDate(l.data)}</td>
      <td style="color:var(--success)">${formatCurrency(l.entradas)}</td>
      <td style="color:var(--danger)">${formatCurrency(l.saidas)}</td>
      <td style="font-weight:600;color:${l.saldo >= 0 ? 'var(--success)' : 'var(--danger)'}">${formatCurrency(l.saldo)}</td>
    </tr>
  `).join('');
}

// --- Bancos ---
async function carregarBancosFinanceiro() {
  try {
    const data = await apiCall('GET', '/financeiro/bancos');
    const tbody = document.getElementById('bancos-tbody');
    if (!tbody) return;
    tbody.innerHTML = data.map(b => `
      <tr>
        <td>${b.id}</td>
        <td>${escapeHtml(b.nome)}</td>
        <td>${b.agencia || '—'} / ${b.conta || '—'}</td>
        <td>${b.tipo}</td>
        <td style="font-weight:600">${formatCurrency(b.saldo_atual)}</td>
        <td><span class="badge badge-${b.status ? 'ativo' : 'inativo'}">${b.status ? 'Ativo' : 'Inativo'}</span></td>
      </tr>
    `).join('') || '<tr><td colspan="6" class="table-empty">Nenhum banco cadastrado.</td></tr>';
  } catch (e) { /* */ }
}

// --- Formas de Pagamento ---
async function carregarFormasPagamento() {
  try {
    const data = await apiCall('GET', '/financeiro/formas-pagamento');
    const tbody = document.getElementById('formas-pagamento-tbody');
    if (!tbody) return;
    tbody.innerHTML = data.map(fp => `
      <tr>
        <td>${fp.id}</td>
        <td>${escapeHtml(fp.nome)}</td>
        <td>${fp.tipo || '—'}</td>
        <td>${fp.prazo_dias}d</td>
        <td>${formatCurrency(fp.valor_minimo)}</td>
        <td>${fp.baixa_direto ? '<span class="badge badge-ativo">Sim</span>' : 'Não'}</td>
        <td>${fp.bloqueado ? '<span class="badge badge-bloqueado">Sim</span>' : 'Não'}</td>
        <td><span class="badge badge-${fp.status ? 'ativo' : 'inativo'}">${fp.status ? 'Ativo' : 'Inativo'}</span></td>
      </tr>
    `).join('') || '<tr><td colspan="8" class="table-empty">Nenhuma forma cadastrada.</td></tr>';
  } catch (e) { /* */ }
}

// --- Eventos ---
function bindFinanceiroEvents() {
  // Tabs
  document.querySelectorAll('.tab-btn[data-tab]').forEach(btn => {
    btn.addEventListener('click', () => ativarTab(btn.dataset.tab));
  });
  // Filtros
  document.getElementById('select-status-cp')?.addEventListener('change', e => carregarContasPagar(e.target.value));
  document.getElementById('select-status-cr')?.addEventListener('change', e => carregarContasReceber(e.target.value));
  document.getElementById('btn-filtrar-fluxo')?.addEventListener('click', carregarFluxoCaixa);

  // Nova conta a pagar
  document.getElementById('btn-nova-cp')?.addEventListener('click', () => {
    document.getElementById('modal-conta-pagar')?.classList.add('open');
  });
  document.getElementById('form-conta-pagar')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const dados = Object.fromEntries(new FormData(e.target));
    dados.valor = parseFloat(dados.valor);
    dados.data_vencimento = new Date(dados.data_vencimento).toISOString();
    try {
      await apiCall('POST', '/financeiro/contas-pagar', dados);
      showNotification('Conta a pagar criada!', 'success');
      document.getElementById('modal-conta-pagar')?.classList.remove('open');
      await carregarContasPagar();
    } catch (e) { /* */ }
  });

  // Nova conta a receber
  document.getElementById('btn-nova-cr')?.addEventListener('click', () => {
    document.getElementById('modal-conta-receber')?.classList.add('open');
  });
  document.getElementById('form-conta-receber')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const dados = Object.fromEntries(new FormData(e.target));
    dados.valor = parseFloat(dados.valor);
    dados.data_vencimento = new Date(dados.data_vencimento).toISOString();
    try {
      await apiCall('POST', '/financeiro/contas-receber', dados);
      showNotification('Conta a receber criada!', 'success');
      document.getElementById('modal-conta-receber')?.classList.remove('open');
      await carregarContasReceber();
    } catch (e) { /* */ }
  });
}
