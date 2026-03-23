(function () {
  const STORAGE_KEY = 'course-search-index-v1';
  let searchIndexPromise = null;

  function normalizeVietnamese(text) {
    return (text || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/đ/g, 'd')
      .replace(/\s+/g, ' ')
      .trim();
  }

  function buildSearchText(item) {
    return normalizeVietnamese([
      item.course_code,
      item.name_vi,
      item.department,
      String(item.credits || ''),
    ].join(' '));
  }

  async function loadSearchIndex() {
    if (searchIndexPromise) return searchIndexPromise;

    const cached = window.sessionStorage.getItem(STORAGE_KEY);
    if (cached) {
      searchIndexPromise = Promise.resolve(JSON.parse(cached));
      return searchIndexPromise;
    }

    searchIndexPromise = fetch('/api/courses/search-index')
      .then(function (response) {
        if (!response.ok) throw new Error('Không tải được chỉ mục tìm kiếm.');
        return response.json();
      })
      .then(function (payload) {
        const items = Array.isArray(payload) ? payload : [];
        window.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(items));
        return items;
      })
      .catch(function () {
        searchIndexPromise = null;
        return [];
      });

    return searchIndexPromise;
  }

  function initNavbarSearch() {
    const shell = document.getElementById('course-search-shell');
    if (!shell) return;

    const toggle = document.getElementById('course-search-toggle');
    const dropdown = document.getElementById('course-search-dropdown');
    const input = document.getElementById('course-search-input');
    const submit = document.getElementById('course-search-submit');
    const results = document.getElementById('course-search-results');
    const status = document.getElementById('course-search-status');
    const advancedLink = document.getElementById('course-search-advanced-link');

    if (!toggle || !dropdown || !input || !submit || !results || !status || !advancedLink) return;

    let timer = null;
    let items = [];
    let activeIndex = -1;

    function syncAdvancedLink() {
      const value = input.value.trim();
      advancedLink.href = value ? '/courses?q=' + encodeURIComponent(value) : '/courses';
    }

    function openDropdown() {
      dropdown.hidden = false;
      toggle.setAttribute('aria-expanded', 'true');
      input.focus();
      syncAdvancedLink();
      loadSearchIndex();
    }

    function closeDropdown() {
      dropdown.hidden = true;
      toggle.setAttribute('aria-expanded', 'false');
      activeIndex = -1;
    }

    function clearResults() {
      items = [];
      activeIndex = -1;
      results.innerHTML = '';
      status.textContent = '';
    }

    function setStatus(message) {
      status.textContent = message || '';
    }

    function setActive(index) {
      const buttons = results.querySelectorAll('.search-result-button');
      buttons.forEach(function (button, idx) {
        button.classList.toggle('is-active', idx === index);
      });
      activeIndex = index;
    }

    function renderSuggestions(payload) {
      items = Array.isArray(payload) ? payload : [];
      results.innerHTML = '';
      activeIndex = -1;

      if (!items.length) {
        setStatus('Không tìm thấy học phần phù hợp');
        return;
      }

      setStatus('');
      items.forEach(function (item, index) {
        const li = document.createElement('li');
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'search-result-button';
        button.innerHTML = '<div class="search-result-title">' + item.name_vi + '</div>' +
          '<div class="search-result-meta">' + item.course_code + ' · ' + (item.department || 'Chưa gán khoa') + ' · ' + item.credits + ' tín chỉ</div>';
        button.addEventListener('mouseenter', function () { setActive(index); });
        button.addEventListener('click', function () { window.location.href = item.url; });
        li.appendChild(button);
        results.appendChild(li);
      });
    }

    function rankSuggestions(keyword, indexItems) {
      const normalized = normalizeVietnamese(keyword);
      if (normalized.length < 2) return [];

      return indexItems
        .map(function (item) {
          const code = normalizeVietnamese(item.course_code);
          const name = normalizeVietnamese(item.name_vi);
          const haystack = item.__searchText || buildSearchText(item);
          let score = 99;
          if (code.startsWith(normalized)) score = 1;
          else if (name.startsWith(normalized)) score = 2;
          else if (code.indexOf(normalized) !== -1) score = 3;
          else if (name.indexOf(normalized) !== -1) score = 4;
          else if (haystack.indexOf(normalized) !== -1) score = 5;
          return { item: item, score: score };
        })
        .filter(function (entry) { return entry.score < 99; })
        .sort(function (a, b) {
          if (a.score !== b.score) return a.score - b.score;
          return String(a.item.course_code).localeCompare(String(b.item.course_code));
        })
        .slice(0, 8)
        .map(function (entry) { return entry.item; });
    }

    async function getSuggestions(keyword) {
      const indexItems = await loadSearchIndex();
      if (indexItems.length) {
        indexItems.forEach(function (item) {
          if (!item.__searchText) item.__searchText = buildSearchText(item);
        });
        return rankSuggestions(keyword, indexItems);
      }
      try {
        const response = await fetch('/api/courses/suggest?q=' + encodeURIComponent(keyword));
        if (!response.ok) return [];
        return await response.json();
      } catch (error) {
        return [];
      }
    }

    toggle.addEventListener('click', function (event) {
      event.stopPropagation();
      if (dropdown.hidden) openDropdown();
      else closeDropdown();
    });

    document.addEventListener('click', function (event) {
      if (!shell.contains(event.target)) closeDropdown();
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') closeDropdown();
    });

    input.addEventListener('input', function () {
      const keyword = input.value.trim();
      syncAdvancedLink();
      window.clearTimeout(timer);
      if (!keyword) {
        clearResults();
        return;
      }
      if (normalizeVietnamese(keyword).length < 2) {
        clearResults();
        setStatus('Nhập ít nhất 2 ký tự');
        return;
      }
      timer = window.setTimeout(async function () {
        setStatus('Đang tìm...');
        renderSuggestions(await getSuggestions(keyword));
      }, 120);
    });

    input.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        if (!items.length) return;
        setActive(Math.min(activeIndex + 1, items.length - 1));
      } else if (event.key === 'ArrowUp') {
        event.preventDefault();
        if (!items.length) return;
        setActive(Math.max(activeIndex - 1, 0));
      } else if (event.key === 'Enter') {
        const keyword = input.value.trim();
        if (!keyword) return;
        event.preventDefault();
        if (activeIndex >= 0 && items[activeIndex]) window.location.href = items[activeIndex].url;
        else window.location.href = '/courses?q=' + encodeURIComponent(keyword);
      }
    });

    submit.addEventListener('click', function () {
      const keyword = input.value.trim();
      window.location.href = keyword ? '/courses?q=' + encodeURIComponent(keyword) : '/courses';
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initNavbarSearch);
  else initNavbarSearch();
})();
