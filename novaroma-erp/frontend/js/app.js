/**
 * NovaRoma ERP — app.js
 * JavaScript principal: navegação SPA, chamadas de API e utilitários globais
 */

const API_BASE = '/api/v1';

// ============================================================
// UTILITÁRIOS
// ============================================================

/** Formata número como moeda brasileira: R$ 1.234,56 */
function formatCurrency(value) {
  return new Intl.NumberFormat('pt-BR', {
    style: 'currency', currency: 'BRL'
  }).format(Number(value) || 0);
}

/** Formata data ISO para dd/mm/aaaa */
function formatDate(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr);
  if (isNaN(d)) return dateStr;
  return d.toLocaleDateString('pt-BR');
}

/** Formata data ISO para dd/mm/aaaa hh:mm */
function formatDateTime(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr);
  if (isNaN(d)) return dateStr;
  return d.toLocaleString('pt-BR');
}

/** Retorna a data atual no formato YYYY-MM-DD (para inputs date) */
function todayISO() {
  return new Date().toISOString().slice(0, 10);
}

/** Retorna o primeiro dia do mês atual no formato YYYY-MM-DD */
function firstDayOfMonthISO() {
  const d = new Date();
  return new Date(d.getFullYear(), d.getMonth(), 1).toISOString().slice(0, 10);
}

/** Escapa HTML para exibição segura */
function escapeHtml(str) {
  const div = document.createElement('div');
  div.appendChild(document.createTextNode(str ?? ''));
  return div.innerHTML;
}

// ============================================================
// NOTIFICAÇÕES TOAST
// ============================================================

function showNotification(message, type = 'info') {
  const container = document.getElementById('toast-container') || createToastContainer();
  const toast = document.createElement('div');
  const icons = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${icons[type] || 'ℹ️'}</span><span>${escapeHtml(message)}</span>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

function createToastContainer() {
  const c = document.createElement('div');
  c.id = 'toast-container';
  c.className = 'toast-container';
  document.body.appendChild(c);
  return c;
}

// ============================================================
// CHAMADAS DE API
// ============================================================

async function apiCall(method, endpoint, data = null) {
  const options = {
    method,
    headers: { 'Content-Type': 'application/json' }
  };
  if (data && method !== 'GET') {
    options.body = JSON.stringify(data);
  }

  try {
    const response = await fetch(`${API_BASE}${endpoint}`, options);
    if (!response.ok) {
      let errDetail = 'Erro na operação';
      try {
        const err = await response.json();
        errDetail = err.detail || errDetail;
      } catch { /* ignora */ }
      throw new Error(errDetail);
    }
    const contentType = response.headers.get('content-type') || '';
    if (contentType.includes('application/json')) {
      return await response.json();
    }
    return await response.text();
  } catch (err) {
    showNotification(err.message, 'error');
    throw err;
  }
}

// ============================================================
// SIDEBAR
// ============================================================

function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const wrapper = document.getElementById('main-wrapper');
  if (window.innerWidth <= 768) {
    sidebar.classList.toggle('mobile-open');
  } else {
    sidebar.classList.toggle('collapsed');
    wrapper.classList.toggle('expanded');
  }
}

function toggleSubmenu(id) {
  const submenu = document.getElementById(id);
  const item = submenu?.previousElementSibling;
  if (!submenu) return;
  const isOpen = submenu.classList.contains('open');
  // Fecha outros submenus
  document.querySelectorAll('.nav-submenu.open').forEach(m => {
    m.classList.remove('open');
    m.previousElementSibling?.classList.remove('open');
  });
  if (!isOpen) {
    submenu.classList.add('open');
    item?.classList.add('open');
  }
}

function setActiveMenu(pageId) {
  document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
  const active = document.querySelector(`[data-page="${pageId}"]`);
  if (active) {
    active.classList.add('active');
    // Abre o submenu pai, se houver
    const submenu = active.closest('.nav-submenu');
    if (submenu) {
      submenu.classList.add('open');
      submenu.previousElementSibling?.classList.add('open');
    }
  }
  // Fecha overlay no mobile
  if (window.innerWidth <= 768) {
    document.getElementById('sidebar')?.classList.remove('mobile-open');
  }
}

// ============================================================
// NAVEGAÇÃO SPA — Carregamento de Páginas
// ============================================================

const pageCache = {};

async function loadPage(pageId) {
  const content = document.getElementById('main-content');
  const title = document.getElementById('page-title');
  const pages = {
    inicio: { path: '/static/pages/dashboard.html', title: 'Início / Dashboard' },
    dashboard: { path: '/static/pages/dashboard.html', title: 'Painel' },
    clientes: { path: '/static/pages/clientes.html', title: 'Cadastro de Clientes' },
    vendas: { path: '/static/pages/vendas.html', title: 'Comercial — Vendas' },
    financeiro: { path: '/static/pages/financeiro.html', title: 'Financeiro' },
    fiscal: { path: '/static/pages/fiscal.html', title: 'Fiscal' },
    relatorios: { path: '/static/pages/relatorios.html', title: 'Relatórios' },
  };

  const page = pages[pageId] || pages['dashboard'];
  if (title) title.textContent = page.title;
  setActiveMenu(pageId);

  // Exibe loader
  content.innerHTML = '<div class="loader"><div class="spinner"></div></div>';

  try {
    let html = pageCache[pageId];
    if (!html) {
      const resp = await fetch(page.path);
      if (!resp.ok) throw new Error('Página não encontrada');
      html = await resp.text();
      pageCache[pageId] = html;
    }
    content.innerHTML = html;
    // Executa scripts inline da página carregada
    content.querySelectorAll('script').forEach(s => {
      const newScript = document.createElement('script');
      if (s.src) newScript.src = s.src;
      else newScript.textContent = s.textContent;
      document.body.appendChild(newScript);
    });
    // Chama a função de inicialização da página, se existir
    const initFn = window[`init${capitalize(pageId)}`];
    if (typeof initFn === 'function') initFn();
  } catch (err) {
    content.innerHTML = `<div class="card"><p style="color:#dc3545">Erro ao carregar página: ${escapeHtml(err.message)}</p></div>`;
  }
}

function capitalize(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

// ============================================================
// EXPORTAÇÕES
// ============================================================

function exportToCSV(endpoint, filename) {
  window.open(`${API_BASE}${endpoint}`, '_blank');
}

function exportToExcel(endpoint, filename) {
  window.open(`${API_BASE}${endpoint}`, '_blank');
}

// ============================================================
// INICIALIZAÇÃO
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
  // Carrega a página inicial
  loadPage('dashboard');

  // Overlay para fechar sidebar no mobile ao clicar fora
  document.addEventListener('click', (e) => {
    if (window.innerWidth <= 768) {
      const sidebar = document.getElementById('sidebar');
      const toggle = document.querySelector('.btn-toggle-sidebar');
      if (sidebar && !sidebar.contains(e.target) && !toggle?.contains(e.target)) {
        sidebar.classList.remove('mobile-open');
      }
    }
  });
});
