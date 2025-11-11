document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('registrationForm');
    const firstNameInput = document.getElementById('firstName');
    const lastNameInput = document.getElementById('lastName');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const submitButton = document.getElementById('submitBtn');

    // Email validation
    function validateEmail(email) {
        const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
        return emailRegex.test(email);
    }

    // Password validation
    function validatePassword(password) {
        const requirements = {
            length: password.length >= 8,
            uppercase: /[A-Z]/.test(password),
            lowercase: /[a-z]/.test(password),
            number: /\d/.test(password)
        };
        return requirements;
    }

    // Update password requirements display
    function updatePasswordRequirements() {
        const password = passwordInput.value;
        const requirements = validatePassword(password);
        
        // Update requirement indicators
        document.querySelectorAll('.password-requirements li').forEach((li, index) => {
            const reqTypes = ['length', 'uppercase', 'lowercase', 'number'];
            if (requirements[reqTypes[index]]) {
                li.classList.add('valid');
                li.classList.remove('invalid');
            } else {
                li.classList.add('invalid');
                li.classList.remove('valid');
            }
        });
    }

    // Email input validation
    emailInput.addEventListener('input', function() {
        if (validateEmail(this.value)) {
            this.classList.remove('email-invalid');
            this.classList.add('email-valid');
        } else {
            this.classList.remove('email-valid');
            this.classList.add('email-invalid');
        }
    });

    // Password input validation
    passwordInput.addEventListener('input', updatePasswordRequirements);

    // Form submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        // Get form values
        const firstName = firstNameInput.value.trim();
        const lastName = lastNameInput.value.trim();
        const email = emailInput.value.trim();
        const password = passwordInput.value;

        // Validate all fields
        if (!firstName || !lastName || !email || !password) {
            showAlert('All fields are required', 'error');
            return;
        }

        if (!validateEmail(email)) {
            showAlert('Please enter a valid email address', 'error');
            return;
        }

        const passwordReqs = validatePassword(password);
        if (!Object.values(passwordReqs).every(req => req)) {
            showAlert('Password does not meet all requirements', 'error');
            return;
        }

        // Disable submit button
        submitButton.disabled = true;
        submitButton.textContent = 'Registering...';

        try {
            // Send registration request
            const response = await fetch('/api/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    first_name: firstName,
                    last_name: lastName,
                    email: email,
                    password: password
                })
            });

            const data = await response.json();

            if (data.success) {
                showAlert('Registration successful! Redirecting to login...', 'success');
                setTimeout(() => {
                    window.location.href = '/login';
                }, 2000);
            } else {
                showAlert(data.message || 'Registration failed. Please try again.', 'error');
                submitButton.disabled = false;
                submitButton.textContent = 'Register';
            }
        } catch (error) {
            console.error('Registration error:', error);
            showAlert('An error occurred. Please try again.', 'error');
            submitButton.disabled = false;
            submitButton.textContent = 'Register';
        }
    });

    // Show alert message
    function showAlert(message, type) {
        // Remove existing alerts
        const existingAlert = document.querySelector('.alert');
        if (existingAlert) {
            existingAlert.remove();
        }

        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;
        
        const container = document.querySelector('.registration-container');
        container.insertBefore(alertDiv, form);

        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }
});