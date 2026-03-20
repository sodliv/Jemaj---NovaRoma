/**
 * vendas.js — Módulo de Vendas
 */

let vendasData = [];
let clientesLista = [];
let vendaEditId = null;

async function initVendas() {
  await Promise.all([carregarVendas(), carregarClientesSelect()]);
  bindVendasEvents();
}

async function carregarVendas(params = {}) {
  try {
    let url = '/vendas?limit=200';
    if (params.busca) url += `&busca=${encodeURIComponent(params.busca)}`;
    if (params.status) url += `&status=${encodeURIComponent(params.status)}`;
    if (params.tipo) url += `&tipo=${encodeURIComponent(params.tipo)}`;
    vendasData = await apiCall('GET', url);
    renderTabelaVendas(vendasData);
  } catch (e) { /* erro já tratado */ }
}

async function carregarClientesSelect() {
  try {
    clientesLista = await apiCall('GET', '/clientes?limit=500');
    const sel = document.getElementById('select-cliente-venda');
    if (sel) {
      sel.innerHTML = '<option value="">Selecione o cliente...</option>' +
        clientesLista.map(c => `<option value="${c.id}">${escapeHtml(c.nome)}</option>`).join('');
    }
  } catch (e) { /* erro já tratado */ }
}

function renderTabelaVendas(lista) {
  const tbody = document.getElementById('vendas-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="10" class="table-empty">Nenhuma venda encontrada.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(v => {
    const clienteNome = clientesLista.find(c => c.id === v.cliente_id)?.nome || `#${v.cliente_id}`;
    return `
      <tr>
        <td>${v.numero}</td>
        <td>${escapeHtml(clienteNome)}</td>
        <td>${formatDate(v.data_emissao)}</td>
        <td>${v.tipo_venda}</td>
        <td>${escapeHtml(v.natureza_operacao || '—')}</td>
        <td>${v.cfop || '—'}</td>
        <td>${v.tipo_nf === '1' ? 'Saída' : 'Entrada'}</td>
        <td>${formatCurrency(v.valor_total)}</td>
        <td><span class="badge badge-${v.status?.toLowerCase()}">${v.status}</span></td>
        <td>
          <button class="btn btn-sm btn-primary" onclick="editarVenda(${v.id})">✏️</button>
          <button class="btn btn-sm btn-danger" onclick="excluirVenda(${v.id})">🗑️</button>
          <button class="btn btn-sm btn-warning" onclick="alterarStatusVenda(${v.id})">🔄</button>
        </td>
      </tr>
    `;
  }).join('');
}

function bindVendasEvents() {
  document.getElementById('btn-nova-venda')?.addEventListener('click', () => abrirModalVenda());
  document.getElementById('input-busca-venda')?.addEventListener('input', aplicarFiltrosVenda);
  document.getElementById('select-status-venda')?.addEventListener('change', aplicarFiltrosVenda);
  document.getElementById('select-tipo-venda')?.addEventListener('change', aplicarFiltrosVenda);
  document.getElementById('form-venda')?.addEventListener('submit', salvarVenda);
  document.getElementById('btn-exportar-planilha-vendas')?.addEventListener('click', () => {
    exportToExcel('/relatorios/exportar/excel?tipo=vendas', 'vendas.xlsx');
  });
  document.getElementById('btn-exportar-csv-vendas')?.addEventListener('click', () => {
    exportToCSV('/relatorios/exportar/csv?tipo=vendas', 'vendas.csv');
  });
}

function aplicarFiltrosVenda() {
  const busca = document.getElementById('input-busca-venda')?.value || '';
  const status = document.getElementById('select-status-venda')?.value || '';
  const tipo = document.getElementById('select-tipo-venda')?.value || '';
  carregarVendas({ busca, status, tipo });
}

function abrirModalVenda(dados = null) {
  vendaEditId = dados?.id || null;
  const modal = document.getElementById('modal-venda');
  const title = document.getElementById('modal-venda-title');
  if (!modal) return;
  if (title) title.textContent = dados ? 'Editar Venda' : 'Nova Venda';
  const form = document.getElementById('form-venda');
  if (form) {
    form.reset();
    if (dados) {
      Object.entries(dados).forEach(([k, v]) => {
        const el = form.querySelector(`[name="${k}"]`);
        if (el && v !== null && v !== undefined) el.value = v;
      });
    }
  }
  modal.classList.add('open');
}

async function editarVenda(id) {
  const v = vendasData.find(x => x.id === id);
  if (v) abrirModalVenda(v);
}

async function salvarVenda(e) {
  e.preventDefault();
  const form = e.target;
  const dados = Object.fromEntries(new FormData(form));
  dados.cliente_id = parseInt(dados.cliente_id);
  dados.valor_desconto = parseFloat(dados.valor_desconto || 0);
  dados.valor_frete = parseFloat(dados.valor_frete || 0);
  dados.itens = [];
  try {
    if (vendaEditId) {
      await apiCall('PUT', `/vendas/${vendaEditId}`, dados);
      showNotification('Venda atualizada!', 'success');
    } else {
      await apiCall('POST', '/vendas', dados);
      showNotification('Venda criada!', 'success');
    }
    fecharModalVenda();
    await carregarVendas();
  } catch (e) { /* erro já mostrado */ }
}

async function excluirVenda(id) {
  if (!confirm('Deseja excluir esta venda?')) return;
  try {
    await apiCall('DELETE', `/vendas/${id}`);
    showNotification('Venda excluída.', 'success');
    await carregarVendas();
  } catch (e) { /* erro */ }
}

async function alterarStatusVenda(id) {
  const v = vendasData.find(x => x.id === id);
  const statusOpcoes = ['LIBERADO', 'BLOQUEADO', 'CANCELADO'];
  const novoStatus = prompt(`Status atual: ${v?.status}\nNovo status (${statusOpcoes.join('/')}):`, v?.status);
  if (!novoStatus || !statusOpcoes.includes(novoStatus.toUpperCase())) return;
  try {
    await apiCall('PUT', `/vendas/${id}/status`, { status: novoStatus.toUpperCase() });
    showNotification('Status atualizado!', 'success');
    await carregarVendas();
  } catch (e) { /* erro */ }
}

function fecharModalVenda() {
  document.getElementById('modal-venda')?.classList.remove('open');
  vendaEditId = null;
}
