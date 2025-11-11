let board = ['', '', '', '', '', '', '', '', ''];
let currentPlayer = 'X';
let gameActive = true;
let gameMode = 'computer'; // 'computer' or 'friend'

const winningConditions = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8], // Rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8], // Columns
    [0, 4, 8], [2, 4, 6]              // Diagonals
];

document.addEventListener('DOMContentLoaded', function() {
    initializeGame();
    
    const newGameBtn = document.getElementById('newGameBtn');
    const feedbackBtn = document.getElementById('feedbackBtn');
    const backBtn = document.getElementById('backBtn');
    
    if (newGameBtn) newGameBtn.addEventListener('click', resetGame);
    if (feedbackBtn) feedbackBtn.addEventListener('click', goToFeedback);
    if (backBtn) backBtn.addEventListener('click', () => window.location.href = '/main');
});

function initializeGame() {
    const cells = document.querySelectorAll('.tictactoe-cell');
    cells.forEach((cell, index) => {
        cell.addEventListener('click', () => handleCellClick(index));
    });
    updateStatus();
}

function handleCellClick(index) {
    if (board[index] !== '' || !gameActive) return;
    
    makeMove(index, currentPlayer);
    
    if (gameActive && gameMode === 'computer' && currentPlayer === 'O') {
        setTimeout(computerMove, 500);
    }
}

function makeMove(index, player) {
    board[index] = player;
    const cell = document.querySelectorAll('.tictactoe-cell')[index];
    cell.textContent = player;
    cell.classList.add('filled');
    
    checkResult();
}

function checkResult() {
    let roundWon = false;
    let winningCombination = [];
    
    for (let i = 0; i < winningConditions.length; i++) {
        const [a, b, c] = winningConditions[i];
        if (board[a] && board[a] === board[b] && board[a] === board[c]) {
            roundWon = true;
            winningCombination = [a, b, c];
            break;
        }
    }
    
    if (roundWon) {
        updateStatus(`Player ${currentPlayer} wins! 🎉`);
        highlightWinner(winningCombination);
        gameActive = false;
        recordGamePlay();
        showFeedbackButton();
        return;
    }
    
    if (!board.includes('')) {
        updateStatus("It's a draw! 🤝");
        gameActive = false;
        recordGamePlay();
        showFeedbackButton();
        return;
    }
    
    currentPlayer = currentPlayer === 'X' ? 'O' : 'X';
    updateStatus();
}

function computerMove() {
    if (!gameActive) return;
    
    // Simple AI: Try to win, block player, or pick random
    let move = findBestMove('O') || findBestMove('X') || getRandomMove();
    
    if (move !== null) {
        makeMove(move, 'O');
    }
}

function findBestMove(player) {
    for (let condition of winningConditions) {
        const [a, b, c] = condition;
        const values = [board[a], board[b], board[c]];
        
        if (values.filter(v => v === player).length === 2 && values.includes('')) {
            return condition[values.indexOf('')];
        }
    }
    return null;
}

function getRandomMove() {
    const emptyIndices = board.map((val, idx) => val === '' ? idx : null).filter(val => val !== null);
    return emptyIndices.length > 0 ? emptyIndices[Math.floor(Math.random() * emptyIndices.length)] : null;
}

function highlightWinner(combination) {
    combination.forEach(index => {
        document.querySelectorAll('.tictactoe-cell')[index].classList.add('winner');
    });
}

function updateStatus(message = null) {
    const statusElement = document.getElementById('gameStatus');
    if (statusElement) {
        statusElement.textContent = message || `Current Player: ${currentPlayer}`;
    }
}

function resetGame() {
    board = ['', '', '', '', '', '', '', '', ''];
    currentPlayer = 'X';
    gameActive = true;
    
    const cells = document.querySelectorAll('.tictactoe-cell');
    cells.forEach(cell => {
        cell.textContent = '';
        cell.classList.remove('filled', 'winner');
    });
    
    updateStatus();
    hideFeedbackButton();
}

function showFeedbackButton() {
    const feedbackBtn = document.getElementById('feedbackBtn');
    if (feedbackBtn) feedbackBtn.style.display = 'inline-block';
}

function hideFeedbackButton() {
    const feedbackBtn = document.getElementById('feedbackBtn');
    if (feedbackBtn) feedbackBtn.style.display = 'none';
}

async function recordGamePlay() {
    try {
        await fetch('/api/games/1/play', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ score: 1 })
        });
    } catch (error) {
        console.error('Failed to record game play:', error);
    }
}

function goToFeedback() {
    window.location.href = '/feedback/1';
}