// Main JavaScript file for EduWell

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Form validation helpers
    var forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Loading state for buttons
    var loadingButtons = document.querySelectorAll('[data-loading]');
    loadingButtons.forEach(function(button) {
        button.addEventListener('click', function() {
            var originalText = button.innerHTML;
            var loadingText = button.getAttribute('data-loading') || 'Loading...';
            
            button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>' + loadingText;
            button.disabled = true;
            
            // Re-enable after 3 seconds as failsafe
            setTimeout(function() {
                button.innerHTML = originalText;
                button.disabled = false;
            }, 3000);
        });
    });

    // Course search functionality
    var searchForm = document.querySelector('#courseSearchForm');
    if (searchForm) {
        var searchInput = searchForm.querySelector('input[name="search"]');
        var timeoutId;
        
        searchInput.addEventListener('input', function() {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(function() {
                // Auto-submit form after 500ms of no typing
                if (searchInput.value.length >= 3 || searchInput.value.length === 0) {
                    searchForm.submit();
                }
            }, 500);
        });
    }

    // Progress tracking
    function updateProgress(lessonId, completed) {
        // This would typically make an AJAX call to update progress
        // For now, we'll just update the UI
        var progressBars = document.querySelectorAll('.progress-bar[data-lesson="' + lessonId + '"]');
        progressBars.forEach(function(bar) {
            if (completed) {
                bar.style.width = '100%';
                bar.setAttribute('aria-valuenow', '100');
            }
        });
    }

    // Quiz functionality
    var quizForm = document.querySelector('#quizForm');
    if (quizForm) {
        var questions = quizForm.querySelectorAll('.question');
        var submitButton = quizForm.querySelector('button[type="submit"]');
        
        // Track answered questions
        function updateQuizProgress() {
            var totalQuestions = questions.length;
            var answeredQuestions = 0;
            
            questions.forEach(function(question) {
                var radioButtons = question.querySelectorAll('input[type="radio"]');
                var isAnswered = false;
                
                radioButtons.forEach(function(radio) {
                    if (radio.checked) {
                        isAnswered = true;
                    }
                });
                
                if (isAnswered) {
                    answeredQuestions++;
                    question.classList.add('answered');
                } else {
                    question.classList.remove('answered');
                }
            });
            
            // Update submit button state
            if (answeredQuestions === totalQuestions) {
                submitButton.disabled = false;
                submitButton.classList.remove('btn-outline-primary');
                submitButton.classList.add('btn-primary');
            } else {
                submitButton.disabled = true;
                submitButton.classList.add('btn-outline-primary');
                submitButton.classList.remove('btn-primary');
            }
            
            // Update progress indicator if it exists
            var progressIndicator = document.querySelector('#quizProgress');
            if (progressIndicator) {
                var percentage = Math.round((answeredQuestions / totalQuestions) * 100);
                progressIndicator.style.width = percentage + '%';
                progressIndicator.setAttribute('aria-valuenow', percentage);
                progressIndicator.textContent = percentage + '%';
            }
        }
        
        // Add event listeners to all radio buttons
        var radioButtons = quizForm.querySelectorAll('input[type="radio"]');
        radioButtons.forEach(function(radio) {
            radio.addEventListener('change', updateQuizProgress);
        });
        
        // Initial progress update
        updateQuizProgress();
    }

    // Video player enhancement
    var videoIframes = document.querySelectorAll('iframe[src*="youtube"], iframe[src*="vimeo"]');
    videoIframes.forEach(function(iframe) {
        iframe.addEventListener('load', function() {
            // Mark video as viewed after it loads
            var lessonId = iframe.getAttribute('data-lesson-id');
            if (lessonId) {
                // This would typically track video viewing
                console.log('Video loaded for lesson:', lessonId);
            }
        });
    });

    // Smooth scrolling for anchor links
    var anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
            var targetId = link.getAttribute('href').substring(1);
            var targetElement = document.getElementById(targetId);
            
            if (targetElement) {
                e.preventDefault();
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Back to top button
    var backToTopButton = document.createElement('button');
    backToTopButton.innerHTML = '<i class="fas fa-chevron-up"></i>';
    backToTopButton.className = 'btn btn-primary btn-floating position-fixed';
    backToTopButton.style.cssText = 'bottom: 2rem; right: 2rem; z-index: 1050; display: none; border-radius: 50%; width: 3rem; height: 3rem;';
    backToTopButton.setAttribute('title', 'Back to top');
    document.body.appendChild(backToTopButton);

    // Show/hide back to top button
    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            backToTopButton.style.display = 'block';
        } else {
            backToTopButton.style.display = 'none';
        }
    });

    // Back to top functionality
    backToTopButton.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });

    // Course enrollment confirmation
    var enrollButtons = document.querySelectorAll('[data-action="enroll"]');
    enrollButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            var courseName = button.getAttribute('data-course-name');
            if (courseName && !confirm('Are you sure you want to enroll in "' + courseName + '"?')) {
                e.preventDefault();
            }
        });
    });

    // Auto-save form data (for long forms)
    var autoSaveForms = document.querySelectorAll('[data-autosave]');
    autoSaveForms.forEach(function(form) {
        var formId = form.getAttribute('id');
        if (!formId) return;
        
        // Load saved data
        var savedData = localStorage.getItem('form_' + formId);
        if (savedData) {
            try {
                var data = JSON.parse(savedData);
                Object.keys(data).forEach(function(name) {
                    var input = form.querySelector('[name="' + name + '"]');
                    if (input && input.type !== 'password') {
                        input.value = data[name];
                    }
                });
            } catch (e) {
                console.error('Error loading saved form data:', e);
            }
        }
        
        // Save data on input
        form.addEventListener('input', function() {
            var formData = new FormData(form);
            var data = {};
            for (var pair of formData.entries()) {
                if (pair[1] && !pair[0].includes('password')) {
                    data[pair[0]] = pair[1];
                }
            }
            localStorage.setItem('form_' + formId, JSON.stringify(data));
        });
        
        // Clear saved data on successful submit
        form.addEventListener('submit', function() {
            localStorage.removeItem('form_' + formId);
        });
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K for search
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            var searchInput = document.querySelector('input[name="search"]');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            var openModals = document.querySelectorAll('.modal.show');
            openModals.forEach(function(modal) {
                var bsModal = bootstrap.Modal.getInstance(modal);
                if (bsModal) {
                    bsModal.hide();
                }
            });
        }
    });
});

// Utility functions
window.EduWell = {
    // Show notification
    showNotification: function(message, type = 'info') {
        var alertDiv = document.createElement('div');
        alertDiv.className = 'alert alert-' + type + ' alert-dismissible fade show position-fixed';
        alertDiv.style.cssText = 'top: 1rem; right: 1rem; z-index: 1060; min-width: 300px;';
        alertDiv.innerHTML = message + '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>';
        
        document.body.appendChild(alertDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(function() {
            if (alertDiv.parentNode) {
                alertDiv.parentNode.removeChild(alertDiv);
            }
        }, 5000);
    },
    
    // Format duration
    formatDuration: function(minutes) {
        var hours = Math.floor(minutes / 60);
        var mins = minutes % 60;
        
        if (hours > 0) {
            return hours + 'h ' + mins + 'm';
        } else {
            return mins + 'm';
        }
    },
    
    // Scroll to element
    scrollTo: function(element) {
        if (typeof element === 'string') {
            element = document.querySelector(element);
        }
        
        if (element) {
            element.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    }
};
