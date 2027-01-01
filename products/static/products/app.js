(function () {
  const tabButtons = Array.from(document.querySelectorAll('[data-tab]'));
  const panels = Array.from(document.querySelectorAll('[data-panel]'));
  function activateTab(name) {
    tabButtons.forEach((button) => button.classList.toggle('active', button.dataset.tab === name));
    panels.forEach((panel) => panel.classList.toggle('active', panel.dataset.panel === name));
    const panel = panels.find((item) => item.dataset.panel === name);
    if (panel) panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  tabButtons.forEach((button) => button.addEventListener('click', () => activateTab(button.dataset.tab)));
  document.querySelectorAll('.next-tab').forEach((button) => button.addEventListener('click', () => activateTab(button.dataset.next)));
  document.querySelectorAll('.prev-tab').forEach((button) => button.addEventListener('click', () => activateTab(button.dataset.prev)));

  // If Django validation returns errors, open the first section containing an error.
  const firstError = document.querySelector('.field-error');
  if (firstError) {
    const panel = firstError.closest('[data-panel]');
    if (panel) activateTab(panel.dataset.panel);
  }

  const code = document.getElementById('id_code');
  const uom = document.getElementById('id_base_uom');
  const stock = document.getElementById('id_opening_stock');
  function updatePreview() {
    const codePreview = document.getElementById('preview-code');
    const uomPreview = document.getElementById('preview-uom');
    const stockPreview = document.getElementById('preview-stock');
    if (codePreview && code) codePreview.textContent = code.value || '—';
    if (uomPreview && uom) uomPreview.textContent = uom.value || '—';
    if (stockPreview && stock) {
      const value = Number(stock.value || 0);
      stockPreview.textContent = Number.isFinite(value) ? value.toFixed(3) : '0.000';
    }
  }
  [code, uom, stock].filter(Boolean).forEach((field) => field.addEventListener('input', updatePreview));
  updatePreview();
})();
