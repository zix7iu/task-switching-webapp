from flask import Flask, render_template, request, redirect, url_for, session
import random, uuid

app = Flask(__name__)
app.secret_key = 'lydia_s_secret_key'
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
            session['mode'] = 'practice_random'
            session['section'] = 0  # Practice mode indicator
        else:
            session['section'] = 1  # Start from section 1 for the main game
            # Randomize starting trial type for the main game
            session['mode'] = random.choice(['OE_first', 'HL_first'])
        
        return redirect(url_for('play'))
    return render_template('index.html')

@app.route('/play', methods=['GET', 'POST'])
def play():
    if 'mode' not in session:
        return redirect(url_for('index'))

    if session['section'] == 0:  # Practice mode
        if session['current_trial'] > 10:
            return redirect(url_for('result'))
        
        if session['current_trial'] >= 1:
            print(session['current_trial'])
            process_trial()
            print(session['current_trial'])

        number, color = get_next_trial(session['mode'], session['current_trial'], session['section'])
        session['current_number'] = number
        session['color'] = color
        session['current_trial'] += 1
        return render_template('practice.html', number=number, color=color)
    else:  # Main game sections
        if session['section'] == 3 and session['current_trial'] > 310:
            return redirect(url_for('result'))
        
        if session['current_trial'] > get_total_trials(session['section']):
            # Automatically advance to the next section or go to results if all sections are complete
            if session['section'] < 3:
                session['section'] += 1
                session['current_trial'] = 0  # Reset trial count for the new section
                session['mode'] = 'random' if session['section'] == 3 else random.choice(['OE_first', 'HL_first'])
                return redirect(url_for('play'))
            else:
                return redirect(url_for('result'))
        else:
            if session['current_trial'] >= 1:
                process_trial()

            number, color = get_next_trial(session['mode'], session['current_trial'], session['section'])
            print(number, color)
            session['current_number'] = number
            session['color'] = color
            session['current_trial'] += 1
            return render_template('play.html', number=number, color=color)

@app.route('/result')
def result():
    return render_template('result.html', trials=session['trials'])

def get_corresponding_answer(raw_key):
    """ Translate the raw key press to a game-related answer """
    mapping = {
        'X': 'High',
        'Z': 'Low',
        'N': 'Odd',
        'M': 'Even',
    }
    return mapping.get(raw_key.upper(), '')

def process_trial():
    print("processing")
    if 'guess' in request.form:
        guess = request.form['guess']
        raw_key = request.form.get('rawKey', '').upper()
        trial_data = {
            'game_id': session['game_id'],
            'section': 'Practice' if session['section'] == 0 else f'Section {session["section"]}',
            'index': session['current_trial'],
            'type': 'High-Low' if session['color'] == 'blue' else 'Odd-Even',
            'number': session['current_number'],
            'raw_guess': raw_key,  # Store the raw key press
            'correspondence': get_corresponding_answer(raw_key),
            'user_guess': guess,
            'correct': evaluate_guess(session['current_number'], session['color'], get_corresponding_answer(raw_key))
        }
        print("Trial Index:", trial_data['index'])
        session['trials'].append(trial_data)

def get_next_trial(mode, trial_index, section):
    if section == 0:  # Practice mode, random choice each trial
        color = random.choice(['pink', 'blue'])
    elif section in [1, 2]:  # Sections 1 and 2 logic based on mode
        is_odd_even = (trial_index // 60 % 2 == 0) if section == 1 else ((trial_index - 1) // 5 % 2 == 0)
        is_odd_even = not is_odd_even if mode == 'HL_first' else is_odd_even
        color = 'pink' if is_odd_even else 'blue'
    else:  # Section 3, random choice each trial
        color = random.choice(['pink', 'blue'])
    number = get_next_number(session.get('previous_number'))
    session['previous_number'] = number
    return number, color

def get_next_number(previous_number):
    options = [n for n in numbers if n != previous_number]
    new_number = random.choice(options)
    session['previous_number'] = new_number
    return new_number

def get_total_trials(section):
    if section == 0:  # Practice mode
        return 10
    elif section == 1:
        return 120
    elif section == 2:
        return 30 
    elif section == 3:
        return 160  

def evaluate_guess(number, color, guess):
    if color == 'blue':
        return (guess == 'High' and number > 5) or (guess == 'Low' and number <= 5)
    else:
        return (guess == 'Odd' and number % 2 != 0) or (guess == 'Even' and number % 2 == 0)

if __name__ == '__main__':
    app.run(debug=True)
