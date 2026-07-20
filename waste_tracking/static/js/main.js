// ==================== FORM VALIDATION ====================

document.addEventListener('DOMContentLoaded', function() {
    // Registration Form Validation
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', function(e) {
            let valid = true;

            const name = document.getElementById('name');
            const email = document.getElementById('email');
            const phone = document.getElementById('phone');
            const password = document.getElementById('password');
            const confirmPassword = document.getElementById('confirm_password');

            // Reset errors
            document.querySelectorAll('.error-text').forEach(el => el.textContent = '');

            // Name validation
            if (name && name.value.trim().length < 2) {
                document.getElementById('nameError').textContent = 'Name must be at least 2 characters';
                valid = false;
            }

            // Email validation
            if (email) {
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                if (!emailRegex.test(email.value)) {
                    document.getElementById('emailError').textContent = 'Please enter a valid email';
                    valid = false;
                }
            }

            // Phone validation
            if (phone && phone.value && !/^\d{10,15}$/.test(phone.value.replace(/[\s\-\+]/g, ''))) {
                document.getElementById('phoneError').textContent = 'Please enter a valid phone number';
                valid = false;
            }

            // Password validation
            if (password && password.value.length < 6) {
                document.getElementById('passwordError').textContent = 'Password must be at least 6 characters';
                valid = false;
            }

            // Confirm password
            if (confirmPassword && password && confirmPassword.value !== password.value) {
                document.getElementById('confirmPasswordError').textContent = 'Passwords do not match';
                valid = false;
            }

            if (!valid) {
                e.preventDefault();
            }
        });
    }

    // Login Form Validation
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            let valid = true;
            document.querySelectorAll('.error-text').forEach(el => el.textContent = '');

            const email = document.getElementById('email');
            const password = document.getElementById('password');

            if (email && !email.value.trim()) {
                document.getElementById('emailError').textContent = 'Email is required';
                valid = false;
            }

            if (password && !password.value) {
                document.getElementById('passwordError').textContent = 'Password is required';
                valid = false;
            }

            if (!valid) {
                e.preventDefault();
            }
        });
    }

    // Waste Form Validation
    const wasteForm = document.getElementById('wasteForm');
    if (wasteForm) {
        wasteForm.addEventListener('submit', function(e) {
            let valid = true;

            const wasteType = document.getElementById('waste_type');
            const wasteCategory = document.getElementById('waste_category');
            const quantity = document.getElementById('quantity');

            if (wasteType && !wasteType.value) {
                alert('Please select a waste type');
                valid = false;
            }

            if (wasteCategory && !wasteCategory.value) {
                alert('Please select a waste category');
                valid = false;
            }

            if (quantity && (!quantity.value || parseFloat(quantity.value) <= 0)) {
                alert('Please enter a valid quantity');
                valid = false;
            }

            if (!valid) {
                e.preventDefault();
            }
        });
    }

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            alert.style.transition = 'all 0.5s ease';
            setTimeout(function() {
                alert.remove();
            }, 500);
        }, 5000);
    });

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
});
