/**
 * clientes.js — Módulo de Clientes
 */

let clientesData = [];
let clienteEditId = null;

async function initClientes() {
  await carregarClientes();
  bindClientesEvents();
}

async function carregarClientes(busca = '', status = '') {
  try {
    let url = '/clientes?limit=200';
    if (busca) url += `&busca=${encodeURIComponent(busca)}`;
    if (status) url += `&status=${encodeURIComponent(status)}`;
    clientesData = await apiCall('GET', url);
    renderTabelaClientes(clientesData);
  } catch (e) { /* erro já tratado em apiCall */ }
}

function renderTabelaClientes(lista) {
  const tbody = document.getElementById('clientes-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="8" class="table-empty">Nenhum cliente encontrado.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(c => `
    <tr>
      <td>${c.id}</td>
      <td>${escapeHtml(c.nome)}</td>
      <td>${escapeHtml(c.cpf_cnpj)}</td>
      <td>${escapeHtml(c.telefone || c.celular || '—')}</td>
      <td>${escapeHtml(c.cidade || '—')}/${escapeHtml(c.estado || '—')}</td>
      <td>${formatCurrency(c.limite_credito)}</td>
      <td><span class="badge badge-${c.status}">${c.status}</span></td>
      <td>
        <button class="btn btn-sm btn-primary" onclick="editarCliente(${c.id})">✏️</button>
        <button class="btn btn-sm btn-danger" onclick="excluirCliente(${c.id})">🗑️</button>
        <button class="btn btn-sm btn-outline" onclick="verHistorico(${c.id})">📋</button>
      </td>
    </tr>
  `).join('');
}

function bindClientesEvents() {
  document.getElementById('btn-novo-cliente')?.addEventListener('click', () => abrirModalCliente());
  document.getElementById('input-busca-cliente')?.addEventListener('input', (e) => {
    const status = document.getElementById('select-status-cliente')?.value || '';
    carregarClientes(e.target.value, status);
  });
  document.getElementById('select-status-cliente')?.addEventListener('change', (e) => {
    const busca = document.getElementById('input-busca-cliente')?.value || '';
    carregarClientes(busca, e.target.value);
  });
  document.getElementById('form-cliente')?.addEventListener('submit', salvarCliente);
}

function abrirModalCliente(dados = null) {
  clienteEditId = dados?.id || null;
  const modal = document.getElementById('modal-cliente');
  const title = document.getElementById('modal-cliente-title');
  if (!modal) return;
  if (title) title.textContent = dados ? 'Editar Cliente' : 'Novo Cliente';
  // Limpa / preenche campos
  const form = document.getElementById('form-cliente');
  if (form) {
    form.reset();
    if (dados) {
      Object.entries(dados).forEach(([k, v]) => {
        const el = form.querySelector(`[name="${k}"]`);
        if (el) el.value = v ?? '';
      });
    }
  }
  modal.classList.add('open');
}

async function editarCliente(id) {
  const c = clientesData.find(x => x.id === id);
  if (c) abrirModalCliente(c);
}

async function salvarCliente(e) {
  e.preventDefault();
  const form = e.target;
  const dados = Object.fromEntries(new FormData(form));
  // Converte campos numéricos
  if (dados.limite_credito) dados.limite_credito = parseFloat(dados.limite_credito);
  try {
    if (clienteEditId) {
      await apiCall('PUT', `/clientes/${clienteEditId}`, dados);
      showNotification('Cliente atualizado com sucesso!', 'success');
    } else {
      await apiCall('POST', '/clientes', dados);
      showNotification('Cliente cadastrado com sucesso!', 'success');
    }
    fecharModalCliente();
    await carregarClientes();
  } catch (err) { /* erro já mostrado */ }
}

async function excluirCliente(id) {
  if (!confirm('Deseja excluir este cliente?')) return;
  try {
    await apiCall('DELETE', `/clientes/${id}`);
    showNotification('Cliente excluído.', 'success');
    await carregarClientes();
  } catch (e) { /* erro já mostrado */ }
}

async function verHistorico(id) {
  try {
    const hist = await apiCall('GET', `/clientes/${id}/historico`);
    const c = clientesData.find(x => x.id === id);
    alert(`Histórico de ${c?.nome || 'cliente'}:\n\nVendas: ${hist.vendas?.length || 0}\nContas a Receber: ${hist.contas_receber?.length || 0}`);
  } catch (e) { /* erro já mostrado */ }
}

function fecharModalCliente() {
  document.getElementById('modal-cliente')?.classList.remove('open');
  clienteEditId = null;
}
