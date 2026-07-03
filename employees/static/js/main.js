document.addEventListener('DOMContentLoaded', function () {
    // 1. Auto fade-out alerts after 4 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            // Using Bootstrap's native Alert class to close the alert smoothly
            if (typeof bootstrap !== 'undefined') {
                const bootstrapAlert = bootstrap.Alert.getOrCreateInstance(alert);
                if (bootstrapAlert) {
                    bootstrapAlert.close();
                }
            } else {
                // Fallback fade out if Bootstrap is not loaded
                alert.style.transition = 'opacity 0.5s ease';
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 500);
            }
        }, 4000);
    });

    // 2. Handle Delete Confirmation Modal (pass employee metadata to modal form)
    const deleteModal = document.getElementById('deleteConfirmModal');
    if (deleteModal) {
        deleteModal.addEventListener('show.bs.modal', function (event) {
            // Button that triggered the modal
            const button = event.relatedTarget;
            
            // Extract info from data-* attributes
            const employeeName = button.getAttribute('data-employee-name');
            const actionUrl = button.getAttribute('data-action-url');

            // Find elements within the modal
            const modalEmployeeName = deleteModal.querySelector('#modal-employee-name');
            const deleteForm = deleteModal.querySelector('#delete-form');

            // Update the modal's content
            if (modalEmployeeName) {
                modalEmployeeName.textContent = employeeName;
            }
            if (deleteForm) {
                deleteForm.setAttribute('action', actionUrl);
            }
        });
    }
});
