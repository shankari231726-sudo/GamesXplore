let selectedRating = 0;
let currentGameId = null;

document.addEventListener('DOMContentLoaded', function() {
    // Get game ID from URL or data attribute
    currentGameId = document.getElementById('feedbackForm')?.dataset.gameId || getGameIdFromUrl();
    
    initializeStarRating();
    setupForm();
    
    const backBtn = document.getElementById('backBtn');
    if (backBtn) backBtn.addEventListener('click', () => window.history.back());
});

function getGameIdFromUrl() {
    const path = window.location.pathname;
    const match = path.match(/\/feedback\/(\d+)/);
    return match ? parseInt(match[1]) : null;
}

function initializeStarRating() {
    const stars = document.querySelectorAll('.star');
    
    stars.forEach((star, index) => {
        star.addEventListener('click', () => {
            selectedRating = index + 1;
            updateStars();
            updateRatingValue();
        });
        
        star.addEventListener('mouseenter', () => {
            highlightStars(index + 1);
        });
    });
    
    const starRating = document.querySelector('.star-rating');
    if (starRating) {
        starRating.addEventListener('mouseleave', () => {
            updateStars();
        });
    }
}

function highlightStars(count) {
    const stars = document.querySelectorAll('.star');
    stars.forEach((star, index) => {
        if (index < count) {
            star.classList.add('active');
        } else {
            star.classList.remove('active');
        }
    });
}

function updateStars() {
    highlightStars(selectedRating);
}

function updateRatingValue() {
    const ratingValue = document.getElementById('ratingValue');
    if (ratingValue) {
        if (selectedRating === 0) {
            ratingValue.textContent = 'Click to rate';
            ratingValue.style.color = '#6b7280';
        } else {
            const labels = ['Poor', 'Fair', 'Good', 'Very Good', 'Excellent'];
            const colors = ['#ef4444', '#f59e0b', '#eab308', '#84cc16', '#10b981'];
            ratingValue.textContent = `${selectedRating} - ${labels[selectedRating - 1]}`;
            ratingValue.style.color = colors[selectedRating - 1];
        }
    }
}

function setupForm() {
    const form = document.getElementById('feedbackForm');
    const commentTextarea = document.getElementById('comment');
    const charCount = document.getElementById('charCount');
    const submitBtn = document.getElementById('submitBtn');
    
    if (commentTextarea && charCount) {
        commentTextarea.addEventListener('input', () => {
            const remaining = 500 - commentTextarea.value.length;
            charCount.textContent = `${remaining} characters remaining`;
            
            if (remaining < 50) {
                charCount.style.color = '#ef4444';
            } else {
                charCount.style.color = '#6b7280';
            }
        });
    }
    
    if (form) {
        form.addEventListener('submit', handleSubmit);
    }
}

async function handleSubmit(e) {
    e.preventDefault();
    
    if (selectedRating === 0) {
        showAlert('Please select a rating', 'error');
        return;
    }
    
    if (!currentGameId) {
        showAlert('Game ID not found', 'error');
        return;
    }
    
    const comment = document.getElementById('comment').value.trim();
    const submitBtn = document.getElementById('submitBtn');
    
    // Disable submit button
    submitBtn.disabled = true;
    submitBtn.textContent = 'Submitting...';
    
    try {
        const response = await fetch('/api/feedback', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                game_id: currentGameId,
                rating: selectedRating,
                comment: comment
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showAlert('Thank you for your feedback!', 'success');
            
            // Reset form
            setTimeout(() => {
                selectedRating = 0;
                updateStars();
                updateRatingValue();
                document.getElementById('comment').value = '';
                document.getElementById('charCount').textContent = '500 characters remaining';
                
                // Redirect back to main page after 2 seconds
                setTimeout(() => {
                    window.location.href = '/main';
                }, 2000);
            }, 1000);
        } else {
            showAlert(data.message || 'Failed to submit feedback', 'error');
            submitBtn.disabled = false;
            submitBtn.textContent = 'Submit Feedback';
        }
    } catch (error) {
        console.error('Feedback submission error:', error);
        showAlert('An error occurred. Please try again.', 'error');
        submitBtn.disabled = false;
        submitBtn.textContent = 'Submit Feedback';
    }
}

function showAlert(message, type) {
    // Remove existing alerts
    const existingAlert = document.querySelector('.alert');
    if (existingAlert) {
        existingAlert.remove();
    }
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    
    const container = document.querySelector('.feedback-container');
    const form = document.getElementById('feedbackForm');
    
    if (container && form) {
        container.insertBefore(alertDiv, form);
    }
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}