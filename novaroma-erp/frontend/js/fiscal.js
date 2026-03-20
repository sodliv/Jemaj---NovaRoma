/**
 * fiscal.js — Módulo Fiscal
 * Tabs: NF-e | MDF-e | Naturezas de Operação
 */

async function initFiscal() {
  ativarTabFiscal('tab-nfe');
  await Promise.all([carregarNotasFiscais(), carregarNaturezasOperacao()]);
  bindFiscalEvents();
}

function ativarTabFiscal(tabId) {
  document.querySelectorAll('.tab-btn-fiscal').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.tab-pane-fiscal').forEach(p => p.classList.remove('active'));
  document.querySelector(`[data-tab-fiscal="${tabId}"]`)?.classList.add('active');
  document.getElementById(tabId)?.classList.add('active');
}

// --- NF-e ---
async function carregarNotasFiscais(tipo = 'NFE', status = '') {
  try {
    let url = `/fiscal/notas-fiscais?tipo=${tipo}`;
    if (status) url += `&status=${status}`;
    const data = await apiCall('GET', url);
    renderNotasFiscais(data);
  } catch (e) { /* */ }
}

function renderNotasFiscais(lista) {
  const tbody = document.getElementById('nfe-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="8" class="table-empty">Nenhuma nota fiscal encontrada.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(n => `
    <tr>
      <td>${n.numero}</td>
      <td>${n.serie}</td>
      <td>${n.cliente_id ? `#${n.cliente_id}` : '—'}</td>
      <td>${formatDate(n.data_emissao)}</td>
      <td>${formatCurrency(n.valor_total)}</td>
      <td><span class="badge badge-${n.status?.toLowerCase()}">${n.status}</span></td>
      <td style="font-size:11px;max-width:120px;overflow:hidden;text-overflow:ellipsis;">${n.chave_acesso || '—'}</td>
      <td>
        ${n.status === 'RASCUNHO' ? `<button class="btn btn-sm btn-success" onclick="emitirNota(${n.id})">📤 Emitir</button>` : ''}
        ${n.status === 'EMITIDA' ? `<button class="btn btn-sm btn-danger" onclick="cancelarNota(${n.id})">❌ Cancelar</button>` : ''}
        ${n.xml_conteudo ? `<button class="btn btn-sm btn-outline" onclick="verXML(${n.id})">📄 XML</button>` : ''}
      </td>
    </tr>
  `).join('');
}

async function emitirNota(id) {
  if (!confirm('Deseja emitir esta nota fiscal?')) return;
  try {
    await apiCall('POST', `/fiscal/notas-fiscais/${id}/emitir`);
    showNotification('Nota fiscal emitida!', 'success');
    await carregarNotasFiscais();
  } catch (e) { /* */ }
}

async function cancelarNota(id) {
  const justificativa = prompt('Justificativa do cancelamento (mínimo 15 caracteres):');
  if (!justificativa || justificativa.length < 15) {
    showNotification('A justificativa deve ter pelo menos 15 caracteres.', 'warning');
    return;
  }
  try {
    await apiCall('POST', `/fiscal/notas-fiscais/${id}/cancelar`, { justificativa });
    showNotification('Nota fiscal cancelada.', 'success');
    await carregarNotasFiscais();
  } catch (e) { /* */ }
}

async function verXML(id) {
  try {
    const data = await apiCall('GET', `/fiscal/notas-fiscais/${id}/xml`);
    const w = window.open('', '_blank');
    w.document.write(`<pre>${escapeHtml(data.xml || 'XML não disponível')}</pre>`);
  } catch (e) { /* */ }
}

// --- Naturezas de Operação ---
async function carregarNaturezasOperacao(status = '') {
  try {
    let url = '/fiscal/naturezas-operacao';
    if (status) url += `?status=${status}`;
    const data = await apiCall('GET', url);
    renderNaturezasOperacao(data);
  } catch (e) { /* */ }
}

function renderNaturezasOperacao(lista) {
  const tbody = document.getElementById('naturezas-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="11" class="table-empty">Nenhuma natureza de operação encontrada.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(n => `
    <tr>
      <td>${escapeHtml(n.descricao)}</td>
      <td>${n.cfop}</td>
      <td>${n.tipo_nf}</td>
      <td>${n.financeiro ? '✅' : '—'}</td>
      <td>${n.fin_nfe || '—'}</td>
      <td>${n.tipo_movimentacao_estoque || '—'}</td>
      <td>${n.devolucao ? '✅' : '—'}</td>
      <td>${n.tipo_doc || '—'}</td>
      <td>${n.pdv ? '✅' : '—'}</td>
      <td><span class="badge badge-${n.status?.toLowerCase()}">${n.status}</span></td>
      <td>
        <button class="btn btn-sm btn-danger" onclick="excluirNatureza(${n.id})">✕</button>
      </td>
    </tr>
  `).join('');
}

async function excluirNatureza(id) {
  showNotification('Exclusão de natureza de operação não disponível via interface.', 'warning');
}

// --- Eventos ---
function bindFiscalEvents() {
  document.querySelectorAll('.tab-btn-fiscal').forEach(btn => {
    btn.addEventListener('click', () => ativarTabFiscal(btn.dataset.tabFiscal));
  });
  document.getElementById('select-status-nfe')?.addEventListener('change', e => {
    carregarNotasFiscais('NFE', e.target.value);
  });
  document.getElementById('select-status-natureza')?.addEventListener('change', e => {
    carregarNaturezasOperacao(e.target.value);
  });
  document.getElementById('btn-nova-nfe')?.addEventListener('click', () => {
    document.getElementById('modal-nfe')?.classList.add('open');
  });
  document.getElementById('btn-nova-natureza')?.addEventListener('click', () => {
    document.getElementById('modal-natureza')?.classList.add('open');
  });
  document.getElementById('form-nfe')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const dados = Object.fromEntries(new FormData(e.target));
    dados.valor_total = parseFloat(dados.valor_total || 0);
    try {
      await apiCall('POST', '/fiscal/notas-fiscais', dados);
      showNotification('Nota fiscal criada!', 'success');
      document.getElementById('modal-nfe')?.classList.remove('open');
      await carregarNotasFiscais();
    } catch (e) { /* */ }
  });
  document.getElementById('form-natureza')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const dados = Object.fromEntries(new FormData(e.target));
    dados.financeiro = dados.financeiro === 'on';
    dados.pdv = dados.pdv === 'on';
    dados.devolucao = dados.devolucao === 'on';
    try {
      await apiCall('POST', '/fiscal/naturezas-operacao', dados);
      showNotification('Natureza de operação criada!', 'success');
      document.getElementById('modal-natureza')?.classList.remove('open');
      await carregarNaturezasOperacao();
    } catch (e) { /* */ }
  });
  document.getElementById('btn-consultar-fornecedor')?.addEventListener('click', async () => {
    const cnpj = document.getElementById('input-cnpj-fornecedor')?.value;
    if (!cnpj) return;
    try {
      const resp = await apiCall('GET', `/fiscal/consultar-fornecedor/${encodeURIComponent(cnpj)}`);
      alert(JSON.stringify(resp, null, 2));
    } catch (e) { /* */ }
  });
}
