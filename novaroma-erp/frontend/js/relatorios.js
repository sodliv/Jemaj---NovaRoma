/**
 * relatorios.js — Módulo de Relatórios
 */

async function initRelatorios() {
  // Define período padrão
  const ini = document.getElementById('relatorio-data-inicio');
  const fim = document.getElementById('relatorio-data-fim');
  if (ini) ini.value = firstDayOfMonthISO();
  if (fim) fim.value = todayISO();
  await carregarRelatorios();
  bindRelatoriosEvents();
}

async function carregarRelatorios() {
  const inicio = document.getElementById('relatorio-data-inicio')?.value || firstDayOfMonthISO();
  const fim = document.getElementById('relatorio-data-fim')?.value || todayISO();
  await Promise.all([
    carregarRelatorioVendas(inicio, fim),
    carregarRelatorioFinanceiro(inicio, fim),
    carregarRelatorioClientes(),
  ]);
}

async function carregarRelatorioVendas(inicio, fim) {
  try {
    const data = await apiCall('GET', `/relatorios/vendas?data_inicio=${inicio}T00:00:00&data_fim=${fim}T23:59:59`);
    // KPIs
    const elFat = document.getElementById('kpi-faturamento');
    const elQtd = document.getElementById('kpi-qtd-vendas');
    const elTicket = document.getElementById('kpi-ticket');
    if (elFat) elFat.textContent = formatCurrency(data.total_faturado);
    if (elQtd) elQtd.textContent = data.quantidade_vendas;
    if (elTicket) elTicket.textContent = formatCurrency(data.ticket_medio);
    // Tabela de vendas
    renderTabelaRelatorioVendas(data.vendas || []);
  } catch (e) { /* */ }
}

function renderTabelaRelatorioVendas(lista) {
  const tbody = document.getElementById('rel-vendas-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="5" class="table-empty">Sem vendas no período.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(v => `
    <tr>
      <td>${v.numero}</td>
      <td>${formatDate(v.data)}</td>
      <td>${v.tipo || '—'}</td>
      <td>${formatCurrency(v.valor_total)}</td>
      <td><span class="badge badge-${v.status?.toLowerCase() || 'liberado'}">${v.status || 'LIBERADO'}</span></td>
    </tr>
  `).join('');
}

async function carregarRelatorioFinanceiro(inicio, fim) {
  try {
    const data = await apiCall('GET', `/relatorios/financeiro?data_inicio=${inicio}T00:00:00&data_fim=${fim}T23:59:59`);
    const elReceitas = document.getElementById('kpi-receitas');
    const elDespesas = document.getElementById('kpi-despesas');
    const elLucro = document.getElementById('kpi-lucro');
    if (elReceitas) elReceitas.textContent = formatCurrency(data.receitas);
    if (elDespesas) elDespesas.textContent = formatCurrency(data.despesas);
    if (elLucro) {
      elLucro.textContent = formatCurrency(data.lucro_bruto);
      elLucro.style.color = data.lucro_bruto >= 0 ? 'var(--success)' : 'var(--danger)';
    }
    renderTabelaRelatorioFinanceiro(data.lancamentos || []);
  } catch (e) { /* */ }
}

function renderTabelaRelatorioFinanceiro(lista) {
  const tbody = document.getElementById('rel-financeiro-tbody');
  if (!tbody) return;
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="4" class="table-empty">Sem lançamentos no período.</td></tr>';
    return;
  }
  tbody.innerHTML = lista.map(l => `
    <tr>
      <td><span class="badge badge-${l.tipo === 'ENTRADA' ? 'ativo' : 'danger'}">${l.tipo}</span></td>
      <td>${escapeHtml(l.descricao)}</td>
      <td style="color:${l.tipo === 'ENTRADA' ? 'var(--success)' : 'var(--danger)'}">${formatCurrency(l.valor)}</td>
      <td>${formatDate(l.data)}</td>
    </tr>
  `).join('');
}

async function carregarRelatorioClientes() {
  try {
    const data = await apiCall('GET', '/relatorios/clientes');
    const tbody = document.getElementById('rel-clientes-tbody');
    if (!tbody) return;
    if (!data.length) {
      tbody.innerHTML = '<tr><td colspan="4" class="table-empty">Nenhum cliente com vendas.</td></tr>';
      return;
    }
    tbody.innerHTML = data.map((c, i) => `
      <tr>
        <td>${i + 1}º</td>
        <td>${escapeHtml(c.nome)}</td>
        <td>${escapeHtml(c.cpf_cnpj)}</td>
        <td>${c.total_vendas}</td>
        <td>${formatCurrency(c.faturamento_total)}</td>
      </tr>
    `).join('');
  } catch (e) { /* */ }
}

function bindRelatoriosEvents() {
  document.getElementById('btn-filtrar-relatorio')?.addEventListener('click', carregarRelatorios);
  document.getElementById('btn-exportar-planilha-rel')?.addEventListener('click', () => {
    const inicio = document.getElementById('relatorio-data-inicio')?.value || firstDayOfMonthISO();
    const fim = document.getElementById('relatorio-data-fim')?.value || todayISO();
    exportToExcel(`/relatorios/exportar/excel?tipo=vendas&data_inicio=${inicio}T00:00:00&data_fim=${fim}T23:59:59`, 'relatorio.xlsx');
  });
  document.getElementById('btn-exportar-csv-rel')?.addEventListener('click', () => {
    const inicio = document.getElementById('relatorio-data-inicio')?.value || firstDayOfMonthISO();
    const fim = document.getElementById('relatorio-data-fim')?.value || todayISO();
    exportToCSV(`/relatorios/exportar/csv?tipo=vendas&data_inicio=${inicio}T00:00:00&data_fim=${fim}T23:59:59`, 'relatorio.csv');
  });
}
