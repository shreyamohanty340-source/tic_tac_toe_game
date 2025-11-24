from flask import Flask, render_template, request, jsonify, session, redirect

app = Flask(__name__)
app.secret_key = 'change_this_to_a_random_secret_key'  # IMPORTANT: Change this to a random secret key for security

def check_winner(board):
    # Check rows, columns, diagonals
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] != '':
            return board[i][0]
        if board[0][i] == board[1][i] == board[2][i] != '':
            return board[0][i]
    if board[0][0] == board[1][1] == board[2][2] != '':
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] != '':
        return board[0][2]
    return None

def is_draw(board):
    return all(cell != '' for row in board for cell in row)

@app.route('/')
def index():
    if not session.get('game_started', False):
        return redirect('/welcome')
    if 'board' not in session:
        session['board'] = [['' for _ in range(3)] for _ in range(3)]
        session['current_player'] = 'X'
        session['game_over'] = False
    scores = session.get('scores', {'X': 0, 'O': 0, 'draws': 0})
    board = session['board']
    current_player = session['current_player']
    game_over = session['game_over']
    winner = check_winner(board)
    draw_status = is_draw(board) and not winner
    initial_state = {
        'board': board,
        'current_player': current_player if not game_over else None,
        'game_over': game_over,
        'winner': winner,
        'draw_status': draw_status,
        'scores': scores
    }
    return render_template('index.html', scores=scores, initial_state=initial_state)

@app.route('/move', methods=['POST'])
def move():
    data = request.get_json()
    row = data['row']
    col = data['col']
    if not (0 <= row < 3 and 0 <= col < 3):
        return jsonify({'board': session['board'], 'winner': None, 'draw': False, 'valid': False, 'message': 'Invalid row or column', 'current_player': session['current_player']})
    board = session['board']
    if board[row][col] == '' and not session['game_over']:
        board[row][col] = session['current_player']
        winner = check_winner(board)
        if winner:
            session['game_over'] = True
            if 'scores' not in session:
                session['scores'] = {'X': 0, 'O': 0, 'draws': 0}
            session['scores'][winner] += 1
            return jsonify({'board': board, 'winner': winner, 'draw': False, 'valid': True, 'current_player': None})
        elif is_draw(board):
            session['game_over'] = True
            if 'scores' not in session:
                session['scores'] = {'X': 0, 'O': 0, 'draws': 0}
            session['scores']['draws'] += 1
            return jsonify({'board': board, 'winner': None, 'draw': True, 'valid': True, 'current_player': None})
        else:
            session['current_player'] = 'O' if session['current_player'] == 'X' else 'X'
            return jsonify({'board': board, 'winner': None, 'draw': False, 'valid': True, 'current_player': session['current_player']})
    return jsonify({'board': board, 'winner': None, 'draw': False, 'valid': False, 'message': 'Invalid move (cell occupied or game over)', 'current_player': session['current_player']})

@app.route('/reset', methods=['POST'])
def reset():
    session['board'] = [['' for _ in range(3)] for _ in range(3)]
    session['current_player'] = 'X'
    session['game_over'] = False
    return jsonify({'board': session['board']})

@app.route('/welcome')
def welcome():
    return render_template('welcome.html')

@app.route('/play', methods=['POST'])
def play():
    session['board'] = [['' for _ in range(3)] for _ in range(3)]
    session['current_player'] = 'X'
    session['game_over'] = False
    session['game_started'] = True
    if 'scores' not in session:
        session['scores'] = {'X': 0, 'O': 0, 'draws': 0}
    return redirect('/')

@app.route('/scores')
def scores():
    return jsonify(session.get('scores', {'X': 0, 'O': 0, 'draws': 0}))

if __name__ == '__main__':
    app.run(debug=True)
