const canvas = document.getElementById('snakeCanvas');
const ctx = canvas.getContext('2d');
const gridSize = 20;
const tileCount = canvas.width / gridSize;

let snake = [{x: 10, y: 10}];
let food = {x: 15, y: 15};
let dx = 0;
let dy = 0;
let score = 0;
let gameLoop;
let gameActive = false;

document.addEventListener('DOMContentLoaded', function() {
    document.addEventListener('keydown', changeDirection);
    
    const startBtn = document.getElementById('startBtn');
    const newGameBtn = document.getElementById('newGameBtn');
    const feedbackBtn = document.getElementById('feedbackBtn');
    const backBtn = document.getElementById('backBtn');
    
    if (startBtn) startBtn.addEventListener('click', startGame);
    if (newGameBtn) newGameBtn.addEventListener('click', resetGame);
    if (feedbackBtn) feedbackBtn.addEventListener('click', () => window.location.href = '/feedback/2');
    if (backBtn) backBtn.addEventListener('click', () => window.location.href = '/main');
    
    drawGame();
});

function startGame() {
    if (gameActive) return;
    gameActive = true;
    document.getElementById('startBtn').style.display = 'none';
    gameLoop = setInterval(update, 100);
}

function update() {
    if (!gameActive) return;
    
    moveSnake();
    
    if (checkCollision()) {
        gameOver();
        return;
    }
    
    if (checkFood()) {
        score += 10;
        updateScore();
        generateFood();
    }
    
    drawGame();
}

function moveSnake() {
    const head = {x: snake[0].x + dx, y: snake[0].y + dy};
    snake.unshift(head);
    
    if (!checkFood()) {
        snake.pop();
    }
}

function changeDirection(event) {
    const key = event.keyCode;
    const UP = 38, DOWN = 40, LEFT = 37, RIGHT = 39;
    
    if (key === UP && dy === 0) { dx = 0; dy = -1; }
    if (key === DOWN && dy === 0) { dx = 0; dy = 1; }
    if (key === LEFT && dx === 0) { dx = -1; dy = 0; }
    if (key === RIGHT && dx === 0) { dx = 1; dy = 0; }
}

function checkCollision() {
    const head = snake[0];
    
    // Wall collision
    if (head.x < 0 || head.x >= tileCount || head.y < 0 || head.y >= tileCount) {
        return true;
    }
    
    // Self collision
    for (let i = 1; i < snake.length; i++) {
        if (head.x === snake[i].x && head.y === snake[i].y) {
            return true;
        }
    }
    
    return false;
}

function checkFood() {
    return snake[0].x === food.x && snake[0].y === food.y;
}

function generateFood() {
    food = {
        x: Math.floor(Math.random() * tileCount),
        y: Math.floor(Math.random() * tileCount)
    };
    
    // Make sure food doesn't spawn on snake
    for (let segment of snake) {
        if (segment.x === food.x && segment.y === food.y) {
            generateFood();
            return;
        }
    }
}

function drawGame() {
    // Clear canvas
    ctx.fillStyle = '#f9fafb';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw snake
    ctx.fillStyle = '#6366f1';
    snake.forEach((segment, index) => {
        if (index === 0) {
            ctx.fillStyle = '#4f46e5'; // Head darker
        } else {
            ctx.fillStyle = '#6366f1';
        }
        ctx.fillRect(segment.x * gridSize, segment.y * gridSize, gridSize - 2, gridSize - 2);
    });
    
    // Draw food
    ctx.fillStyle = '#ef4444';
    ctx.fillRect(food.x * gridSize, food.y * gridSize, gridSize - 2, gridSize - 2);
}

function updateScore() {
    const scoreElement = document.getElementById('scoreValue');
    if (scoreElement) {
        scoreElement.textContent = score;
    }
}

function gameOver() {
    gameActive = false;
    clearInterval(gameLoop);
    
    const statusElement = document.getElementById('gameStatus');
    if (statusElement) {
        statusElement.textContent = `Game Over! Your score: ${score}`;
    }
    
    document.getElementById('startBtn').style.display = 'inline-block';
    document.getElementById('startBtn').textContent = 'Play Again';
    document.getElementById('feedbackBtn').style.display = 'inline-block';
    
    recordGamePlay();
}

function resetGame() {
    clearInterval(gameLoop);
    snake = [{x: 10, y: 10}];
    food = {x: 15, y: 15};
    dx = 0;
    dy = 0;
    score = 0;
    gameActive = false;
    
    updateScore();
    document.getElementById('gameStatus').textContent = 'Use arrow keys to move';
    document.getElementById('startBtn').style.display = 'inline-block';
    document.getElementById('startBtn').textContent = 'Start Game';
    document.getElementById('feedbackBtn').style.display = 'none';
    
    drawGame();
}

async function recordGamePlay() {
    try {
        await fetch('/api/games/2/play', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ score: score })
        });
    } catch (error) {
        console.error('Failed to record game play:', error);
    }
}