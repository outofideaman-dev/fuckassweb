
(function () {
  function autoResize(textarea) {
    if (!textarea) return;
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
  }

  function initAutoResize(root) {
    root.querySelectorAll('textarea[data-auto-resize]').forEach(function (textarea) {
      autoResize(textarea);
      textarea.addEventListener('input', function () {
        autoResize(textarea);
      });
    });
  }

  function initDeleteConfirm(root) {
    root.querySelectorAll('form[action*="/delete"], [data-confirm]').forEach(function (target) {
      const form = target.tagName === 'FORM' ? target : target.closest('form');
      const button = target.tagName === 'FORM' ? null : target;
      if (!form || form.dataset.boundDeleteConfirm === '1') return;
      form.dataset.boundDeleteConfirm = '1';
      form.addEventListener('submit', function (event) {
        const message = (button && button.dataset.confirm) || form.dataset.confirm || 'Bạn chắc chắn muốn xóa dữ liệu này?';
        if (!window.confirm(message)) event.preventDefault();
      });
    });
  }

  function updateRepeaterTitles(container) {
    container.querySelectorAll('[data-repeater-item]').forEach(function (item, index) {
      const title = item.querySelector('[data-repeater-item-title]');
      if (!title) return;
      const base = title.dataset.baseTitle || title.textContent.trim().replace(/\s+#\d+$/, '');
      title.dataset.baseTitle = base;
      title.textContent = base + ' #' + (index + 1);
    });
  }

  function bindRepeater(container) {
    if (container.dataset.repeaterBound === '1') return;
    container.dataset.repeaterBound = '1';

    const list = container.querySelector('[data-repeater-list]');
    const template = container.querySelector('template[data-repeater-template]');
    const addButton = container.querySelector('[data-repeater-add]');
    if (!list || !template || !addButton) return;

    addButton.addEventListener('click', function () {
      const wrapper = document.createElement('div');
      wrapper.innerHTML = template.innerHTML.trim();
      const item = wrapper.firstElementChild;
      if (!item) return;
      list.appendChild(item);
      initAutoResize(item);
      updateRepeaterTitles(container);
    });

    list.addEventListener('click', function (event) {
      const removeButton = event.target.closest('[data-repeater-remove]');
      if (!removeButton) return;
      const item = removeButton.closest('[data-repeater-item]');
      if (!item) return;
      item.remove();
      updateRepeaterTitles(container);
    });

    updateRepeaterTitles(container);
  }

  function renderPreviewItem(input) {
    const title = input.dataset.previewTitle || input.value;
    const meta = input.dataset.previewMeta || '';
    const div = document.createElement('div');
    div.className = 'selection-preview__chip';
    div.innerHTML = '<div><div class="selection-preview__chip-title"></div><div class="selection-preview__chip-meta"></div></div>';
    div.querySelector('.selection-preview__chip-title').textContent = title;
    div.querySelector('.selection-preview__chip-meta').textContent = meta;
    return div;
  }

  function bindSelectionPanel(panel) {
    if (panel.dataset.selectionBound === '1') return;
    panel.dataset.selectionBound = '1';

    const filterInput = panel.querySelector('[data-selection-filter]');
    const countNode = panel.querySelector('[data-selection-count]');
    const emptyNode = panel.querySelector('[data-selection-empty]');
    const previewList = panel.querySelector('[data-selection-preview-list]');
    const previewCount = panel.querySelector('[data-selection-preview-count]');
    const previewEmpty = panel.querySelector('[data-selection-preview-empty]');
    const items = Array.from(panel.querySelectorAll('[data-selection-item]'));

    function updateFilter() {
      const keyword = (filterInput ? filterInput.value : '').trim().toLowerCase();
      let visible = 0;
      items.forEach(function (item) {
        const haystack = (item.dataset.search || '').toLowerCase();
        const match = !keyword || haystack.includes(keyword);
        item.hidden = !match;
        if (match) visible += 1;
      });
      if (emptyNode) emptyNode.hidden = visible !== 0;
    }

    function updateSelectionState() {
      const checkedInputs = [];
      items.forEach(function (item) {
        const input = item.querySelector('input[type="checkbox"]');
        const selected = !!(input && input.checked);
        item.classList.toggle('is-selected', selected);
        if (selected) checkedInputs.push(input);
      });

      if (countNode) countNode.textContent = checkedInputs.length + ' đã chọn';
      if (previewCount) previewCount.textContent = checkedInputs.length + ' mục';

      if (previewList) {
        previewList.innerHTML = '';
        checkedInputs.forEach(function (input) {
          previewList.appendChild(renderPreviewItem(input));
        });
      }
      if (previewEmpty) previewEmpty.hidden = checkedInputs.length !== 0;
    }

    if (filterInput) filterInput.addEventListener('input', updateFilter);
    panel.addEventListener('change', function (event) {
      if (event.target.matches('input[type="checkbox"]')) updateSelectionState();
    });

    updateFilter();
    updateSelectionState();
  }

  function initAdminUI() {
    const root = document;
    initDeleteConfirm(root);
    initAutoResize(root);
    root.querySelectorAll('[data-repeater]').forEach(bindRepeater);
    root.querySelectorAll('[data-selection-panel]').forEach(bindSelectionPanel);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initAdminUI);
  else initAdminUI();
})();
