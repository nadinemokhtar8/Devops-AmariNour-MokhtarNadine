/* =========================================================
   IT Incident Manager – JavaScript
   ========================================================= */

// ── Delete confirmation modal ────────────────────────────
function confirmDelete(id, title) {
  const modal = document.getElementById('deleteModal');
  const form  = document.getElementById('deleteForm');
  const label = document.getElementById('deleteIncidentTitle');

  if (!modal || !form) return;

  form.action = '/incidents/' + id + '/delete';
  if (label) label.textContent = '"' + title + '"';

  const bsModal = new bootstrap.Modal(modal);
  bsModal.show();
}

// ── Bootstrap form validation ────────────────────────────
document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('incidentForm');
  if (form) {
    form.addEventListener('submit', function (event) {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add('was-validated');
    });
  }

  // Auto-dismiss alerts after 5 seconds
  document.querySelectorAll('.alert.alert-dismissible').forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 5000);
  });
});
