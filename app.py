import eventlet
eventlet.monkey_patch()

import os
import random
import string
import copy
from flask import Flask, render_template, request, session
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# ==================== ДАННЫЕ ИГРЫ ====================
GAME_DATA = {
    1: {
        "themes": {
            "История": [
                {"q": "В каком году началась Вторая мировая война?", "a": "1939", "points": 100},
                {"q": "Кто был первым президентом США?", "a": "Джордж Вашингтон", "points": 200},
                {"q": "В каком году пала Берлинская стена?", "a": "1989", "points": 300},
                {"q": "Кто открыл Америку?", "a": "Христофор Колумб", "points": 400},
                {"q": "В каком году основан Санкт-Петербург?", "a": "1703", "points": 500},
            ],
            "Наука": [
                {"q": "Какой газ преобладает в атмосфере Земли?", "a": "Азот", "points": 100},
                {"q": "Кто открыл закон всемирного тяготения?", "a": "Исаак Ньютон", "points": 200},
                {"q": "Какой химический элемент обозначается символом Au?", "a": "Золото", "points": 300},
                {"q": "Сколько планет в Солнечной системе?", "a": "8", "points": 400},
                {"q": "Как называется ближайшая к Земле звезда?", "a": "Солнце", "points": 500},
            ],
            "География": [
                {"q": "Самая длинная река в мире?", "a": "Нил", "points": 100},
                {"q": "Столица Австралии?", "a": "Канберра", "points": 200},
                {"q": "Самый большой океан?", "a": "Тихий", "points": 300},
                {"q": "Самая высокая гора?", "a": "Эверест", "points": 400},
                {"q": "Сколько континентов на Земле?", "a": "6", "points": 500},
            ],
            "Искусство": [
                {"q": "Кто написал «Мону Лизу»?", "a": "Леонардо да Винчи", "points": 100},
                {"q": "Кто написал «Войну и мир»?", "a": "Лев Толстой", "points": 200},
                {"q": "В каком музее хранится «Мона Лиза»?", "a": "Лувр", "points": 300},
                {"q": "Кто написал «Лунную сонату»?", "a": "Бетховен", "points": 400},
                {"q": "Кто автор «Гарри Поттера»?", "a": "Джоан Роулинг", "points": 500},
            ],
        }
    },
    2: {
        "themes": {
            "История": [
                {"q": "В каком году распался СССР?", "a": "1991", "points": 500},
                {"q": "Кто был первым космонавтом?", "a": "Юрий Гагарин", "points": 600},
                {"q": "В каком году началась Первая мировая война?", "a": "1914", "points": 700},
                {"q": "Кто был последним императором России?", "a": "Николай II", "points": 800},
                {"q": "В каком году была Французская революция?", "a": "1789", "points": 900},
                {"q": "Кто был первым президентом России?", "a": "Борис Ельцин", "points": 1000},
            ],
            "Наука": [
                {"q": "Какой элемент имеет атомный номер 1?", "a": "Водород", "points": 500},
                {"q": "Кто сформулировал теорию относительности?", "a": "Альберт Эйнштейн", "points": 600},
                {"q": "Как называется процесс деления клетки?", "a": "Митоз", "points": 700},
                {"q": "Какая планета самая большая?", "a": "Юпитер", "points": 800},
                {"q": "Что измеряется в джоулях?", "a": "Энергия", "points": 900},
                {"q": "Какой газ растения поглощают?", "a": "Углекислый газ", "points": 1000},
            ],
            "География": [
                {"q": "Самое глубокое озеро в мире?", "a": "Байкал", "points": 500},
                {"q": "Столица Канады?", "a": "Оттава", "points": 600},
                {"q": "Самый маленький океан?", "a": "Северный Ледовитый", "points": 700},
                {"q": "Самая длинная горная цепь?", "a": "Анды", "points": 800},
                {"q": "Сколько стран в Африке?", "a": "54", "points": 900},
                {"q": "Самая большая пустыня?", "a": "Сахара", "points": 1000},
            ],
        }
    },
    3: {
        "themes": {
            "История": [
                {"q": "В каком году был основан Рим?", "a": "753 до н.э.", "points": 1000},
                {"q": "Кто был первым императором Рима?", "a": "Август", "points": 1100},
                {"q": "В каком году Колумб открыл Америку?", "a": "1492", "points": 1200},
                {"q": "Кто был первым президентом США?", "a": "Джордж Вашингтон", "points": 1300},
                {"q": "В каком году закончилась Вторая мировая война?", "a": "1945", "points": 1400},
                {"q": "Кто был первым человеком на Луне?", "a": "Нил Армстронг", "points": 1500},
            ],
            "Наука": [
                {"q": "Какой элемент самый распространённый во Вселенной?", "a": "Водород", "points": 1000},
                {"q": "Кто открыл электрон?", "a": "Дж. Дж. Томсон", "points": 1100},
                {"q": "Как называется наука о наследственности?", "a": "Генетика", "points": 1200},
                {"q": "Какая планета ближе всего к Солнцу?", "a": "Меркурий", "points": 1300},
                {"q": "Что такое скорость света?", "a": "299 792 458 м/с", "points": 1400},
                {"q": "Кто открыл пенициллин?", "a": "Александр Флеминг", "points": 1500},
            ],
        }
    }
}

MODIFIERS = [
    {"name": "×2", "type": "double"},
    {"name": "×0.5", "type": "half"},
    {"name": "Отрицательный", "type": "negative"},
    {"name": "Пропуск", "type": "skip"},
]

# ==================== ЛОГИКА ====================

rooms = {}

def generate_room_id():
    while True:
        room_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        if room_id not in rooms:
            return room_id

def prepare_round(round_num):
    data = copy.deepcopy(GAME_DATA[round_num])
    themes = data["themes"]
    all_questions = []
    for t_name, questions in themes.items():
        for i, q in enumerate(questions):
            all_questions.append((t_name, i))
    
    random.shuffle(all_questions)
    secret_slots = all_questions[:2]
    modifier_slots = all_questions[2:4]
    
    for t_name, i in secret_slots:
        themes[t_name][i]["is_secret"] = True
    
    for t_name, i in modifier_slots:
        mod = random.choice(MODIFIERS)
        themes[t_name][i] = {
            "is_modifier": True,
            "modifier_name": mod["name"],
            "modifier_type": mod["type"],
            "points": themes[t_name][i]["points"],
            "q": "",
            "a": ""
        }
    return themes

def get_player_list(room_id):
    if room_id not in rooms:
        return []
    return [{'name': p['name'], 'score': p['score'], 'sid': sid, 'bonus_picks': p.get('bonus_picks', 0)}
            for sid, p in rooms[room_id]['players'].items()]

def broadcast_players(room_id):
    emit('update_player_list', {'players': get_player_list(room_id)}, room=room_id)

def get_current_player(room_id):
    room = rooms[room_id]
    if not room['turn_order']:
        return None
    return room['turn_order'][room['current_turn']]

def advance_turn(room_id):
    room = rooms[room_id]
    current_sid = get_current_player(room_id)
    if current_sid and room['players'].get(current_sid, {}).get('bonus_picks', 0) > 0:
        room['players'][current_sid]['bonus_picks'] -= 1
        return
    room['current_turn'] = (room['current_turn'] + 1) % len(room['turn_order'])

def check_round_end(room_id):
    room = rooms[room_id]
    total_questions = 0
    used_questions = 0
    for theme, questions in room['themes'].items():
        for q in questions:
            total_questions += 1
            if q.get('used'):
                used_questions += 1
                
    if total_questions > 0 and total_questions == used_questions:
        room['round'] += 1
        if room['round'] <= 3:
            room['themes'] = prepare_round(room['round'])
            room['turn_order'] = list(room['players'].keys())
            room['current_turn'] = 0
            for p in room['players'].values():
                p['bonus_picks'] = 0
            emit('round_started', {
                'round': room['round'],
                'themes': room['themes'],
                'current_player': get_current_player(room_id)
            }, room=room_id)
        else:
            emit('game_over', {'message': 'Все раунды завершены!'}, room=room_id)

@app.route('/')
def index():
    return render_template('index.html')

# ==================== АДМИН ====================

@socketio.on('create_room')
def handle_create_room(data):
    if data.get('password') != '135792468':
        emit('error', {'msg': 'Неверный пароль администратора'})
        return
    room_id = generate_room_id()
    rooms[room_id] = {
        'admin_sid': request.sid,
        'players': {},
        'round': 0,
        'themes': {},
        'is_started': False,
        'active_question': None,
        'turn_order': [],
        'current_turn': 0,
        'supergame': None
    }
    join_room(room_id)
    session['room_id'] = room_id
    session['is_admin'] = True
    emit('room_created', {'room_id': room_id})

@socketio.on('admin_start_round')
def handle_start_round(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms or rooms[room_id]['admin_sid'] != request.sid:
        return
    round_num = data.get('round')
    if round_num not in (1, 2, 3):
        return
    room = rooms[room_id]
    room['round'] = round_num
    room['themes'] = prepare_round(round_num)
    room['is_started'] = True
    room['turn_order'] = list(room['players'].keys())
    room['current_turn'] = 0
    for p in room['players'].values():
        p['bonus_picks'] = 0
    emit('round_started', {
        'round': round_num,
        'themes': room['themes'],
        'current_player': get_current_player(room_id)
    }, room=room_id)

@socketio.on('admin_resolve_answer')
def handle_resolve_answer(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms or rooms[room_id]['admin_sid'] != request.sid:
        return
    active = rooms[room_id]['active_question']
    if not active or not active.get('buzzed_sid'):
        return
    
    sid = active['buzzed_sid']
    if sid not in rooms[room_id]['players']:
        return
        
    correct = bool(data.get('correct'))
    q = active['data']
    points = q['points']
    
    mod = q.get('modifier_type', 'normal')
    if mod == 'half': points = max(1, points // 2)
    elif mod == 'double': points *= 2
    elif mod == 'negative': points = -points if correct else abs(points)
    
    player = rooms[room_id]['players'][sid]
    
    if correct:
        player['score'] += points
        emit('answer_result', {
            'correct': True,
            'player_name': player['name'],
            'points_change': points,
            'new_score': player['score'],
            'answer': q['a']
        }, room=room_id)
        
        # Закрываем вопрос
        rooms[room_id]['active_question'] = None
        broadcast_players(room_id)
        advance_turn(room_id)
        check_round_end(room_id)
        emit('turn_changed', {'current_player': get_current_player(room_id)}, room=room_id)
        emit('themes_updated', {'themes': rooms[room_id]['themes']}, room=room_id)
        
    else:
        # Неверно: штраф, но вопрос остается активным
        player['score'] -= points
        broadcast_players(room_id)
        
        # Запоминаем, кто уже ошибся
        if 'wrong_players' not in active:
            active['wrong_players'] = []
        active['wrong_players'].append(sid)
        
        # Сбрасываем нажатие, чтобы другие могли нажать
        active['buzzed_sid'] = None
        
        emit('wrong_answer', {
            'player_name': player['name'],
            'points_change': -points,
            'new_score': player['score'],
            'wrong_sid': sid
        }, room=room_id)

@socketio.on('admin_cancel_question')
def handle_admin_cancel_question():
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms or rooms[room_id]['admin_sid'] != request.sid:
        return
    active = rooms[room_id]['active_question']
    if not active:
        return
        
    rooms[room_id]['active_question'] = None
    advance_turn(room_id)
    check_round_end(room_id)
    emit('question_cancelled', room=room_id)
    emit('turn_changed', {'current_player': get_current_player(room_id)}, room=room_id)
    emit('themes_updated', {'themes': rooms[room_id]['themes']}, room=room_id)

@socketio.on('admin_adjust_score')
def handle_adjust_score(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms or rooms[room_id]['admin_sid'] != request.sid:
        return
    sid = data.get('player_sid')
    try:
        delta = int(data.get('delta'))
    except (ValueError, TypeError):
        return
    if sid in rooms[room_id]['players']:
        rooms[room_id]['players'][sid]['score'] += delta
        broadcast_players(room_id)

@socketio.on('admin_start_supergame')
def handle_start_supergame(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms or rooms[room_id]['admin_sid'] != request.sid:
        return
    room = rooms[room_id]
    if len(room['players']) < 2:
        emit('error', {'msg': 'Нужно хотя бы 2 игрока'})
        return
    supergame_themes = ["Космос", "Животные", "Кино", "Музыка", "Спорт", "Еда", "Технологии", "Литература", "Мифология", "Страны", "Наука", "Искусство"]
    room['supergame'] = {
        'themes': supergame_themes,
        'removal_turn': 0,
        'bets': {},
        'answers': {},
        'phase': 'removal'
    }
    emit('supergame_started', {
        'themes': supergame_themes,
        'players': get_player_list(room_id),
        'current_remover': list(room['players'].keys())[0]
    }, room=room_id)

# ==================== ИГРОК ====================

@socketio.on('join_room')
def handle_join_room(data):
    room_id = (data.get('room_id') or '').upper().strip()
    name = (data.get('name') or '').strip()
    if not name or not room_id:
        emit('error', {'msg': 'Введите имя и код комнаты'})
        return
    if room_id not in rooms:
        emit('error', {'msg': 'Комната не найдена'})
        return
    if rooms[room_id]['is_started']:
        emit('error', {'msg': 'Игра уже началась'})
        return
    join_room(room_id)
    session['room_id'] = room_id
    session['is_admin'] = False
    rooms[room_id]['players'][request.sid] = {'name': name, 'score': 0, 'sid': request.sid, 'bonus_picks': 0}
    emit('joined_successfully', {'room_id': room_id, 'player_name': name})
    broadcast_players(room_id)

@socketio.on('select_question')
def handle_select_question(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms:
        return
    room = rooms[room_id]
    current_sid = get_current_player(room_id)
    if request.sid != current_sid:
        emit('error', {'msg': 'Сейчас не ваш ход'})
        return
    t_name = data.get('theme')
    q_idx = data.get('q_idx')
    if t_name not in room['themes'] or not (0 <= q_idx < len(room['themes'][t_name])):
        return
    question = room['themes'][t_name][q_idx]
    if question.get('used'):
        return
        
    room['themes'][t_name][q_idx]['used'] = True
    emit('themes_updated', {'themes': room['themes']}, room=room_id)
    
    if question.get('is_secret'):
        room['active_question'] = {
            'type': 'secret',
            'data': question,
            'theme': t_name,
            'q_idx': q_idx,
            'secret_holder': request.sid,
            'buzzed_sid': None,
            'wrong_players': []
        }
        emit('secret_question_choose', {
            'points': question['points'],
            'players': get_player_list(room_id),
            'holder_sid': request.sid
        }, room=request.sid)
        emit('admin_secret_question', {
            'question': question['q'],
            'answer': question['a'],
            'points': question['points'],
            'holder_name': room['players'][request.sid]['name']
        }, room=room['admin_sid'])
        return
        
    if question.get('is_modifier'):
        room['active_question'] = {
            'type': 'modifier',
            'data': question,
            'theme': t_name,
            'q_idx': q_idx,
            'buzzed_sid': None,
            'wrong_players': []
        }
        emit('show_question', {
            'question': '⚡ СПЕЦВОПРОС ⚡',
            'points': question['points'],
            'theme': t_name
        }, room=room_id)
        emit('admin_show_modifier', {
            'modifier_name': question['modifier_name'],
            'points': question['points'],
            'answer': 'Модификатор'
        }, room=room['admin_sid'])
        return
        
    room['active_question'] = {
        'type': 'normal',
        'data': question,
        'theme': t_name,
        'q_idx': q_idx,
        'buzzed_sid': None,
        'wrong_players': []
    }
    emit('show_question', {
        'question': question['q'],
        'points': question['points'],
        'theme': t_name
    }, room=room_id)
    emit('admin_show_answer', {'answer': question['a']}, room=room['admin_sid'])

@socketio.on('secret_assign')
def handle_secret_assign(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms:
        return
    room = rooms[room_id]
    active = room['active_question']
    if not active or active.get('type') != 'secret' or active.get('secret_holder') != request.sid:
        return
    target_sid = data.get('target_sid')
    if target_sid not in room['players']:
        return
    active['buzzed_sid'] = target_sid
    active['type'] = 'normal'
    target_name = room['players'][target_sid]['name']
    emit('secret_assigned', {
        'question': active['data']['q'],
        'points': active['data']['points'],
        'target_name': target_name,
        'target_sid': target_sid
    }, room=room_id)
    emit('admin_secret_assigned', {
        'target_name': target_name,
        'answer': active['data']['a']
    }, room=room['admin_sid'])

@socketio.on('buzz')
def handle_buzz():
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms:
        return
    room = rooms[room_id]
    active = room['active_question']
    if not active:
        return
    if active['buzzed_sid'] is not None:
        return
    # Проверяем, не ошибался ли уже этот игрок
    if request.sid in active.get('wrong_players', []):
        emit('error', {'msg': 'Вы уже ответили неправильно на этот вопрос!'})
        return
        
    active['buzzed_sid'] = request.sid
    player_name = room['players'].get(request.sid, {}).get('name', '???')
    emit('buzz_result', {
        'player_name': player_name,
        'sid': request.sid
    }, room=room_id)

# ==================== СУПЕРИГРА ====================

@socketio.on('supergame_remove_theme')
def handle_supergame_remove_theme(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms:
        return
    room = rooms[room_id]
    sg = room.get('supergame')
    if not sg or sg['phase'] != 'removal':
        return
    theme = data.get('theme')
    if theme not in sg['themes']:
        return
    sg['themes'].remove(theme)
    if len(sg['themes']) == 1:
        sg['phase'] = 'betting'
        emit('supergame_betting', {
            'theme': sg['themes'][0],
            'players': get_player_list(room_id)
        }, room=room_id)
    else:
        sg['removal_turn'] = (sg['removal_turn'] + 1) % len(room['turn_order'])
        next_sid = room['turn_order'][sg['removal_turn']]
        emit('supergame_theme_removed', {
            'removed': theme,
            'themes': sg['themes'],
            'next_remover': next_sid
        }, room=room_id)

@socketio.on('supergame_place_bet')
def handle_supergame_place_bet(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms:
        return
    room = rooms[room_id]
    sg = room.get('supergame')
    if not sg or sg['phase'] != 'betting':
        return
    bet = data.get('bet')
    try:
        bet = int(bet)
    except (ValueError, TypeError):
        return
    player = room['players'].get(request.sid)
    if not player:
        return
    bet = max(0, min(bet, player['score']))
    sg['bets'][request.sid] = bet
    emit('supergame_bet_placed', {
        'player_name': player['name'],
        'bet': bet,
        'total_bets': len(sg['bets']),
        'total_players': len(room['players'])
    }, room=room_id)
    if len(sg['bets']) == len(room['players']):
        sg['phase'] = 'answering'
        emit('supergame_question', {
            'theme': sg['themes'][0],
            'question': 'Суперигра: назовите самую большую планету Солнечной системы.',
            'answer': 'Юпитер'
        }, room=room_id)

@socketio.on('supergame_answer')
def handle_supergame_answer(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms:
        return
    room = rooms[room_id]
    sg = room.get('supergame')
    if not sg or sg['phase'] != 'answering':
        return
    answer = (data.get('answer') or '').strip()
    if not answer:
        return
    sg['answers'][request.sid] = answer
    player = room['players'].get(request.sid)
    if player:
        emit('supergame_answer_received', {
            'player_name': player['name']
        }, room=room_id)
    if len(sg['answers']) == len(room['players']):
        sg['phase'] = 'results'
        results = []
        for sid, ans in sg['answers'].items():
            p = room['players'][sid]
            results.append({
                'name': p['name'],
                'answer': ans,
                'bet': sg['bets'].get(sid, 0),
                'sid': sid
            })
        emit('supergame_results', {
            'results': results,
            'correct_answer': 'Юпитер'
        }, room=room_id)
        emit('admin_supergame_results', {
            'results': results,
            'correct_answer': 'Юпитер'
        }, room=room['admin_sid'])

@socketio.on('admin_supergame_resolve')
def handle_admin_supergame_resolve(data):
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms or rooms[room_id]['admin_sid'] != request.sid:
        return
    room = rooms[room_id]
    sg = room.get('supergame')
    if not sg or sg['phase'] != 'results':
        return
    winner_sid = data.get('winner_sid')
    if winner_sid not in room['players']:
        return
    for sid, bet in sg['bets'].items():
        if sid == winner_sid:
            room['players'][sid]['score'] += bet
        else:
            room['players'][sid]['score'] -= bet
    broadcast_players(room_id)
    emit('supergame_finished', {
        'winner_name': room['players'][winner_sid]['name'],
        'winner_score': room['players'][winner_sid]['score']
    }, room=room_id)
    room['supergame'] = None

# ==================== ОБЩЕЕ ====================

@socketio.on('disconnect')
def handle_disconnect():
    room_id = session.get('room_id')
    if not room_id or room_id not in rooms:
        return
    if request.sid == rooms[room_id]['admin_sid']:
        emit('room_closed', {'reason': 'Админ покинул игру'}, room=room_id)
        del rooms[room_id]
    elif request.sid in rooms[room_id]['players']:
        del rooms[room_id]['players'][request.sid]
        broadcast_players(room_id)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)
