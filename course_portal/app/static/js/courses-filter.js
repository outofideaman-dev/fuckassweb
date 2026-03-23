(function () {
  function initCoursesFilter() {
    const form = document.querySelector('form[action="/courses"], form[action$="/courses"]');
    if (!form) return;

    const queryInput = form.querySelector('input[name="q"]');
    const selects = form.querySelectorAll('select');

    if (queryInput) {
      queryInput.addEventListener('blur', function () {
        queryInput.value = queryInput.value.trim();
      });
    }

    selects.forEach(function (select) {
      select.addEventListener('change', function () {
        if (form.dataset.autoSubmit === 'true') {
          form.requestSubmit();
        }
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initCoursesFilter);
  } else {
    initCoursesFilter();
  }
})();
