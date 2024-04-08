from flask import Flask, render_template, request, redirect, url_for, session
import random, uuid

app = Flask(__name__)
app.secret_key = 'your_very_secret_key'
numbers = [1, 2, 3, 4, 6, 7, 8, 9]

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        session.clear()
        session['trials'] = []
        session['previous_number'] = None
        session['current_trial'] = 0
        session['game_id'] = str(uuid.uuid4())
        
        if 'practice' in request.form:
            session['mode'] = 'practice'
            session['section'] = 0
        else:
            session['mode'] = random.choice(['OE-HL', 'HL-OE'])
            session['section'] = 1
        
        return redirect(url_for('play'))
    return render_template('index.html')

@app.route('/play', methods=['GET', 'POST'])
def play():
    if 'section' not in session:
        return redirect(url_for('index'))

    if request.method == 'POST' or session['current_trial'] == 0:
        process_trial()

        total_trials = get_total_trials(session['section'])
        if session['current_trial'] > total_trials:
            if session['section'] == 0:
                return redirect(url_for('result'))
            elif session['section'] < 3:
                return render_template('continue.html', section=session['section'] + 1)
            else:
                return redirect(url_for('result'))

    number, color = get_next_trial(session['current_trial'], session['section'])
    session['current_number'] = number
    session['color'] = color
    return render_template('play.html', number=number, color=color)

@app.route('/continue', methods=['POST'])
def continue_game():
    session['section'] += 1
    session['current_trial'] = 0
    if session['section'] == 2:
        session['mode'] = random.choice(['OE-HL', 'HL-OE'])
    elif session['section'] == 3:
        session['mode'] = 'Random'
    return redirect(url_for('play'))

@app.route('/result')
def result():
    return render_template('result.html', trials=session['trials'])

def process_trial():
    if session['current_trial'] > 0:
        guess = request.form.get('guess', '')
        trial_data = {
            'game_id': session['game_id'],
            'section': 'Practice' if session['section'] == 0 else session['section'],
            'index': session['current_trial'],
            'type': 'High-Low' if session['color'] == 'blue' else 'Odd-Even',
            'number': session['current_number'],
            'user_guess': guess,
            'correct': evaluate_guess(session['current_number'], session['color'], guess)
        }
        session['trials'].append(trial_data)
    session['current_trial'] += 1

def get_next_trial(trial_index, section):
    if section == 0:  # Practice mode with random types for each trial
        color = random.choice(['pink', 'blue'])  # Odd-Even or High-Low
    elif section in [1, 2]:
        # Determine color based on the current section and trial index
        if section == 1:
            half = 60
            color = 'pink' if (session['mode'] == 'OE-HL' and trial_index <= half) or \
                              (session['mode'] == 'HL-OE' and trial_index > half) else 'blue'
        else:  # section 2 logic
            cycle = (trial_index - 1) // 5 % 2
            color = 'pink' if cycle == 0 else 'blue'
    else:  # section 3 random choice
        color = random.choice(['pink', 'blue'])
    
    return get_next_number(session.get('previous_number')), color

def get_next_number(previous_number):
    options = [n for n in numbers if n != previous_number]
    new_number = random.choice(options)
    session['previous_number'] = new_number
    return new_number

def get_total_trials(section):
    if section == 0:  # Practice mode
        return 10
    elif section == 1:
        return 120  # First section logic
    elif section == 2:
        return 30  # Second section logic
    else:  # Third section logic
        return 160

def evaluate_guess(number, color, guess):
    if color == 'blue':
        return (guess == 'high' and number > 5) or (guess == 'low' and number <= 5)
    else:
        return (guess == 'odd' and number % 2 != 0) or (guess == 'even' and number % 2 == 0)

if __name__ == '__main__':
    app.run(debug=True)

