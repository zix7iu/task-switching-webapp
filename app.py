from flask import Flask, render_template, request, redirect, url_for, session
import random

app = Flask(__name__)
app.secret_key = 'your_very_secret_key'

numbers = [1, 2, 3, 4, 6, 7, 8, 9]

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        session['mode'] = request.form['mode']
        session['trials'] = []
        session['previous_number'] = None
        session['current_trial'] = 0  # Initialize the trial counter
        return redirect(url_for('play'))
    return render_template('index.html')

@app.route('/play', methods=['GET', 'POST'])
def play():
    mode = session.get('mode')
    if not mode:
        return redirect(url_for('index'))

    if request.method == 'POST':
        guess = request.form['guess']
        trial_data = {
            'index': session['current_trial'] + 1,
            'type': 'High-Low' if session['color'] == 'blue' else 'Odd-Even',
            'number': session['current_number'],
            'user_guess': guess,
            'correct': evaluate_guess(session['current_number'], session['color'], guess)
        }
        session['trials'].append(trial_data)
        session['current_trial'] += 1  # Increment trial counter after each guess

    if session['current_trial'] >= get_total_trials(mode):
        return redirect(url_for('result'))

    number, color = get_next_trial(mode, session['current_trial'])
    session['current_number'] = number
    session['color'] = color
    return render_template('play.html', number=number, color=color)

@app.route('/result')
def result():
    return render_template('result.html', trials=session['trials'])

def get_next_number():
    previous_number = session.get('previous_number')
    number = random.choice([n for n in numbers if n != previous_number])
    session['previous_number'] = number
    return number

def get_next_trial(mode, trial_index):
    if mode == 'section1':
        # First 60 trials are odd-even, next 60 are high-low
        color = 'pink' if trial_index < 60 else 'blue'
    elif mode == 'section2':
        # Alternating sets of 5 trials between odd-even and high-low
        cycle_index = (trial_index // 5) % 2
        color = 'pink' if cycle_index == 0 else 'blue'
    elif mode == 'section3':
        # Randomly choosing trial type
        color = random.choice(['pink', 'blue'])
    number = get_next_number()
    return number, color

def get_total_trials(mode):
    if mode == 'section1':
        return 120  # 60 odd-even + 60 high-low
    elif mode == 'section2':
        return 30  # 5 sets of 6 trials
    elif mode == 'section3':
        return 160  # Random trials
    return 0

def evaluate_guess(number, color, guess):
    if color == 'blue':
        return (guess == 'high' and number > 5) or (guess == 'low' and number <= 5)
    else:
        return (guess == 'odd' and number % 2 != 0) or (guess == 'even' and number % 2 == 0)

if __name__ == '__main__':
    app.run(debug=True)


