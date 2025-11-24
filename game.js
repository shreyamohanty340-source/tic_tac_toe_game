document.addEventListener('DOMContentLoaded', function() {
    const boardElement = document.getElementById('board');

    if (boardElement) {
        // Game page logic
        const statusElement = document.getElementById('status');
        const resetButton = document.getElementById('reset');
        const cells = document.querySelectorAll('.cell');

        const initialState = JSON.parse(document.getElementById('initial-state').textContent);
        let currentPlayer = initialState.current_player || 'X';
        let gameOver = initialState.game_over;

        // Function to update the scoreboard
        function updateScoreboard(scores) {
            document.getElementById('scoreboard').textContent = `X Wins: ${scores.X}, O Wins: ${scores.O}, Draws: ${scores.draws}`;
        }

        // Function to update the board display
        function updateBoard(board) {
            cells.forEach((cell, index) => {
                const row = Math.floor(index / 3);
                const col = index % 3;
                cell.textContent = board[row][col];
                cell.className = 'cell ' + (board[row][col] ? board[row][col].toLowerCase() : '');
            });
        }

        // Initialize from server state
        updateBoard(initialState.board);
        updateScoreboard(initialState.scores);
        if (gameOver) {
            if (initialState.winner) {
                statusElement.textContent = `${initialState.winner} wins!`;
            } else if (initialState.draw_status) {
                statusElement.textContent = "It's a draw!";
            }
        } else {
            statusElement.textContent = `Player ${currentPlayer}'s turn`;
        }

        // Add click listeners to cells
        cells.forEach(cell => {
            cell.addEventListener('click', function() {
                if (gameOver || this.textContent !== '') return;
                const row = parseInt(this.dataset.row);
                const col = parseInt(this.dataset.col);
                fetch('/move', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ row: row, col: col })
                })
                .then(response => response.json())
                .then(data => {
                    updateBoard(data.board);
                    if (!data.valid) {
                        statusElement.textContent = data.message || 'Invalid move!';
                        return;
                    }
                    if (data.winner) {
                        statusElement.textContent = `${data.winner} wins!`;
                        gameOver = true;
                        fetch('/scores').then(r => r.json()).then(updateScoreboard);
                    } else if (data.draw) {
                        statusElement.textContent = "It's a draw!";
                        gameOver = true;
                        fetch('/scores').then(r => r.json()).then(updateScoreboard);
                    } else {
                        currentPlayer = data.current_player;
                        statusElement.textContent = `Player ${currentPlayer}'s turn`;
                    }
                })
                .catch(error => console.error('Error:', error));
            });
        });

        // Add click listener to reset button
        resetButton.addEventListener('click', function() {
            fetch('/reset', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                updateBoard(data.board);
                currentPlayer = 'X';
                gameOver = false;
                statusElement.textContent = "Player X's turn";
                fetch('/scores').then(r => r.json()).then(updateScoreboard);
            })
            .catch(error => console.error('Error:', error));
        });
    } else {
        // Welcome page logic
        const yesButton = document.getElementById('yes');
        const noButton = document.getElementById('no');
        const noMessage = document.getElementById('no-message');

        yesButton.addEventListener('click', function() {
            fetch('/play', {
                method: 'POST'
            })
            .then(() => window.location = '/')
            .catch(error => console.error('Error:', error));
        });

        noButton.addEventListener('click', function() {
            noMessage.style.display = 'block';
        });
    }
});
