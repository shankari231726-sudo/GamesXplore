const words = [
    'JAVASCRIPT', 'PYTHON', 'PROGRAMMING', 'DEVELOPER', 'COMPUTER',
    'ALGORITHM', 'DATABASE', 'FUNCTION', 'VARIABLE', 'INTERFACE',
    'FRAMEWORK', 'BACKEND', 'FRONTEND', 'SOFTWARE', 'HARDWARE'
];

let selectedWord = '';
let guessedLetters = [];
let remainingGuesses = 6;
let gameActive = false;

document.addEventListener('DOMContentLoaded', function() {
    const newGameBtn = document.getElementById('newGameBtn');
    const feedbackBtn = document.getElementById('feedbackBtn');
    const backBtn = document.getElementById('backBtn');
    
    if (newGameBtn) newGameBtn.addEventListener('click', startNewGame);
    if (feedbackBtn) feedbackBtn.addEventListener('click', () => window.location.href = '/feedback/3');
    if (backBtn) backBtn.addEventListener('click', () => window.location.href = '/main');
    
    createKeyboard();
    startNewGame();
});

function startNewGame() {
    selectedWord = words[Math.floor(Math.random() * words.length)];
    guessedLetters = [];
    remainingGuesses = 6;
    gameActive = true;
    
    updateDisplay();
    resetKeyboard();
    document.getElementById('feedbackBtn').style.display = 'none';
    document.getElementById('gameStatus').textContent = 'Guess the word!';
}

function createKeyboard() {
    const keyboard = document.getElementById('keyboard');
    if (!keyboard) return;
    
    keyboard.innerHTML = '';
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    
    for (let letter of letters) {
        const button = document.createElement('button');
        button.className = 'key-btn';
        button.textContent = letter;
        button.onclick = () => guessLetter(letter, button);
        keyboard.appendChild(button);
    }
}

function guessLetter(letter, button) {
    if (!gameActive || guessedLetters.includes(letter)) return;
    
    guessedLetters.push(letter);
    button.disabled = true;
    button.classList.add('used');
    
    if (selectedWord.includes(letter)) {
        button.classList.add('correct');
        updateDisplay();
        checkWin();
    } else {
        button.classList.add('incorrect');
        remainingGuesses--;
        updateDisplay();
        checkLoss();
    }
}

function updateDisplay() {
    // Update word display
    const wordDisplay = document.getElementById('wordDisplay');
    if (wordDisplay) {
        wordDisplay.innerHTML = selectedWord
            .split('')
            .map(letter => `<span class="letter">${guessedLetters.includes(letter) ? letter : '_'}</span>`)
            .join('');
    }
    
    // Update remaining guesses
    const remainingElement = document.getElementById('remainingGuesses');
    if (remainingElement) {
        remainingElement.textContent = remainingGuesses;
    }
    
    // Update hangman drawing
    updateHangmanDrawing();
}

function updateHangmanDrawing() {
    const drawing = document.getElementById('hangmanDrawing');
    if (!drawing) return;
    
    const stages = ['😊', '😐', '😟', '😧', '😰', '😱', '💀'];
    drawing.textContent = stages[6 - remainingGuesses];
    drawing.style.fontSize = '80px';
}

function checkWin() {
    const allGuessed = selectedWord.split('').every(letter => guessedLetters.includes(letter));
    
    if (allGuessed) {
        gameActive = false;
        document.getElementById('gameStatus').textContent = '🎉 Congratulations! You Won! 🎉';
        document.getElementById('gameStatus').style.color = '#10b981';
        document.getElementById('feedbackBtn').style.display = 'inline-block';
        disableKeyboard();
        recordGamePlay(true);
    }
}

function checkLoss() {
    if (remainingGuesses === 0) {
        gameActive = false;
        document.getElementById('gameStatus').textContent = `Game Over! The word was: ${selectedWord}`;
        document.getElementById('gameStatus').style.color = '#ef4444';
        document.getElementById('wordDisplay').innerHTML = selectedWord
            .split('')
            .map(letter => `<span class="letter revealed">${letter}</span>`)
            .join('');
        document.getElementById('feedbackBtn').style.display = 'inline-block';
        disableKeyboard();
        recordGamePlay(false);
    }
}

function resetKeyboard() {
    const buttons = document.querySelectorAll('.key-btn');
    buttons.forEach(button => {
        button.disabled = false;
        button.classList.remove('used', 'correct', 'incorrect');
    });
}

function disableKeyboard() {
    const buttons = document.querySelectorAll('.key-btn');
    buttons.forEach(button => {
        button.disabled = true;
    });
}

async function recordGamePlay(won) {
    try {
        await fetch('/api/games/3/play', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ score: won ? 1 : 0 })
        });
    } catch (error) {
        console.error('Failed to record game play:', error);
    }
}