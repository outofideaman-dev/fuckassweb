(function () {
  function esc(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function d(value) {
    return value === null || value === undefined || value === "" ? "-" : esc(value);
  }

  function list(items) {
    if (!items || !items.length) return '<p class="muted">Chưa có dữ liệu.</p>';
    return '<ul class="list-clean">' + items.map(function (item) { return "<li>" + item + "</li>"; }).join("") + "</ul>";
  }

  function table(headers, rows) {
    return '<div class="table-wrap"><table><thead><tr>' +
      headers.map(function (h) { return "<th>" + esc(h) + "</th>"; }).join("") +
      '</tr></thead><tbody>' +
      rows.map(function (row) {
        return "<tr>" + row.map(function (cell) { return "<td>" + d(cell) + "</td>"; }).join("") + "</tr>";
      }).join("") +
      "</tbody></table></div>";
  }

  function renderSection(card, section, payload) {
    switch (section) {
      case "overview":
        card.innerHTML =
          '<h3 class="section-title">Thông tin tổng quát</h3>' +
          list([
            "<strong>Số giờ lý thuyết:</strong> " + d(payload.class_hours),
            "<strong>Số giờ thực hành:</strong> " + d(payload.practice_hours),
            "<strong>Số giờ tự học:</strong> " + d(payload.self_study_hours),
            "<strong>Quy định học phần:</strong> " + d(payload.regulations),
            "<strong>Tên phiên bản:</strong> " + d(payload.version_name),
            "<strong>Thời điểm hiệu chỉnh:</strong> " + d(payload.adjusted_time),
            "<strong>Ghi chú phê duyệt:</strong> " + d(payload.decision_note)
          ]) +
          '<h4 style="margin:16px 0 8px;">Học phần tiên quyết</h4>' +
          (payload.prerequisites && payload.prerequisites.length
            ? list(payload.prerequisites.map(function (item) {
                return d(item.course_code) + " - " + d(item.name_vi);
              }))
            : '<p class="muted">Chưa có học phần tiên quyết.</p>');
        break;
      case "lecturers":
        card.innerHTML =
          '<h3 class="section-title">Giảng viên phụ trách</h3>' +
          (payload.items && payload.items.length
            ? list(payload.items.map(function (lecturer) {
                return "<strong>" + d(lecturer.full_name) + "</strong><br><span class=\"muted\">" + d(lecturer.email) + "</span>";
              }))
            : '<p class="muted">Chưa có giảng viên được gán cho phiên bản hiện hành.</p>');
        break;
      case "resources":
        card.innerHTML =
          '<h3 class="section-title">Tài liệu học tập</h3>' +
          (payload.items && payload.items.length
            ? list(payload.items.map(function (resource) {
                var html = "<strong>" + d(resource.title || resource.resource_type) + "</strong>";
                html += "<br><span class=\"muted\">" + d(resource.resource_type) + "</span>";
                html += "<br><span>" + d(resource.content) + "</span>";
                if (resource.link) html += '<br><a href="' + esc(resource.link) + '" target="_blank" rel="noopener noreferrer">Mở liên kết</a>';
                return html;
              }))
            : '<p class="muted">Chưa có tài liệu học tập.</p>');
        break;
      case "goals":
        card.innerHTML =
          '<h3 class="section-title">Mục tiêu học phần</h3>' +
          (payload.items && payload.items.length
            ? list(payload.items.map(function (goal) {
                var html = "<strong>" + d(goal.goal_code) + "</strong> - " + d(goal.description);
                if (goal.program_outcome) html += '<br><span class="muted">Liên kết CTĐT: ' + d(goal.program_outcome) + '</span>';
                return html;
              }))
            : '<p class="muted">Chưa có mục tiêu học phần.</p>');
        break;
      case "outcomes":
        card.innerHTML =
          '<h3 class="section-title">Chuẩn đầu ra (CLO)</h3>' +
          (payload.items && payload.items.length
            ? table(["Mã CLO", "Mô tả", "Mức độ", "Mục tiêu liên quan"], payload.items.map(function (item) {
                return [item.clo_code, item.description, item.level, item.goal_code];
              }))
            : '<p class="muted">Chưa có dữ liệu CLO.</p>');
        break;
      case "assessments":
        card.innerHTML =
          '<h3 class="section-title">Đánh giá học phần</h3>' +
          (payload.items && payload.items.length
            ? table(["Loại đánh giá", "Nội dung", "Thời điểm", "Trọng số", "CLO"], payload.items.map(function (item) {
                return [item.assessment_type, item.content, item.schedule, item.weight ? item.weight + "%" : "-", item.clos];
              }))
            : '<p class="muted">Chưa có dữ liệu đánh giá.</p>');
        break;
      case "lesson-plans":
        card.innerHTML =
          '<h3 class="section-title">Kế hoạch giảng dạy</h3>' +
          (payload.items && payload.items.length
            ? table(["Tuần", "Chủ đề", "Nội dung", "Hoạt động dạy học", "Đánh giá", "CLO"], payload.items.map(function (item) {
                return [item.week_no, item.title, item.content, item.teaching_activity, item.assessment, item.clos];
              }))
            : '<p class="muted">Chưa có kế hoạch giảng dạy.</p>');
        break;
    }
  }

  function loadSection(courseCode, card) {
    var section = card.getAttribute("data-section");
    var endpoint = {
      "overview": "overview",
      "lecturers": "lecturers",
      "resources": "resources",
      "goals": "goals",
      "outcomes": "outcomes",
      "assessments": "assessments",
      "lesson-plans": "lesson-plans"
    }[section];

    if (!endpoint) return Promise.resolve();

    return fetch("/api/courses/" + encodeURIComponent(courseCode) + "/" + endpoint, {
      headers: { "Accept": "application/json" }
    })
      .then(function (res) { return res.json(); })
      .then(function (payload) { renderSection(card, section, payload); })
      .catch(function () {
        card.innerHTML = '<h3 class="section-title">' + esc(card.querySelector(".section-title")?.textContent || "Mục") + '</h3><p class="muted">Không tải được dữ liệu.</p>';
      });
  }

  function init() {
    var root = document.getElementById("course-detail-lazy-root");
    if (!root) return;
    var courseCode = root.dataset.courseCode;
    if (!courseCode) return;

    var cards = Array.prototype.slice.call(root.querySelectorAll(".detail-card"));
    if (!cards.length) return;

    // Load first section immediately, then stagger the rest.
    loadSection(courseCode, cards[0]);
    cards.slice(1).forEach(function (card, index) {
      setTimeout(function () { loadSection(courseCode, card); }, 120 * (index + 1));
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
