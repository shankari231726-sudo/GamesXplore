document.addEventListener('DOMContentLoaded', async function() {
    // Check authentication
    await checkAuth();
    
    // Load games
    await loadGames();
    
    // Setup logout button
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }
});

// Check if user is authenticated
async function checkAuth() {
    try {
        const response = await fetch('/api/check-auth');
        const data = await response.json();
        
        if (!data.authenticated) {
            window.location.href = '/login';
        } else {
            // Display user info
            const userNameElement = document.getElementById('userName');
            const userEmailElement = document.getElementById('userEmail');
            
            if (userNameElement) userNameElement.textContent = data.user.name || 'User';
            if (userEmailElement) userEmailElement.textContent = data.user.email || '';
        }
    } catch (error) {
        console.error('Auth check failed:', error);
        window.location.href = '/login';
    }
}

// Load games from API
async function loadGames() {
    try {
        const response = await fetch('/api/games');
        const data = await response.json();
        
        if (data.success && data.games) {
            displayGames(data.games);
        }
    } catch (error) {
        console.error('Failed to load games:', error);
        showErrorMessage('Failed to load games. Please refresh the page.');
    }
}

// Display games as cards
function displayGames(games) {
    const gamesGrid = document.getElementById('gamesGrid');
    if (!gamesGrid) return;
    
    gamesGrid.innerHTML = '';
    
    const gameIcons = {
        'Tic Tac Toe': '⭕❌',
        'Snake': '🐍',
        'Hangman': '🎯'
    };
    
    games.forEach(game => {
        const gameCard = createGameCard(game, gameIcons[game.name] || '🎮');
        gamesGrid.appendChild(gameCard);
    });
}

// Create game card element
function createGameCard(game, icon) {
    const card = document.createElement('div');
    card.className = 'game-card';
    card.onclick = () => playGame(game);
    
    const stars = generateStars(game.average_rating || 0);
    
    card.innerHTML = `
        <div class="game-icon">${icon}</div>
        <div class="game-content">
            <h3 class="game-title">${game.name}</h3>
            <p class="game-description">${game.description}</p>
            <div class="game-footer">
                <div class="game-rating">
                    <div class="stars">${stars}</div>
                    <span class="rating-value">${(game.average_rating || 0).toFixed(1)}</span>
                    <span class="rating-count">(${game.total_plays || 0} plays)</span>
                </div>
                <button class="play-btn">Play Now</button>
            </div>
        </div>
    `;
    
    return card;
}

// Generate star rating display
function generateStars(rating) {
    const fullStars = Math.floor(rating);
    const halfStar = rating % 1 >= 0.5;
    let stars = '';
    
    for (let i = 0; i < fullStars; i++) {
        stars += '★';
    }
    if (halfStar) {
        stars += '⯨';
    }
    for (let i = stars.length; i < 5; i++) {
        stars += '☆';
    }
    
    return stars;
}

// Navigate to game
function playGame(game) {
    const gameName = game.name.toLowerCase().replace(/\s+/g, '');
    window.location.href = `/game/${gameName}`;
}

// Handle logout
async function handleLogout() {
    try {
        const response = await fetch('/api/logout', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            window.location.href = '/login';
        }
    } catch (error) {
        console.error('Logout failed:', error);
        alert('Logout failed. Please try again.');
    }
}

// Show error message
function showErrorMessage(message) {
    const gamesGrid = document.getElementById('gamesGrid');
    if (gamesGrid) {
        gamesGrid.innerHTML = `<div class="error-message">${message}</div>`;
    }
}
