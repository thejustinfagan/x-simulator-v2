"""Seed Battle Chess game into X Simulator v2 with board images."""
import json, sys, time, os, shutil

# Find Battle_Dinghy repo
BD_PATH = os.environ.get('BATTLE_DINGHY_PATH')
if not BD_PATH:
    for p in ['/tmp/Battle_Dinghy_clean', os.path.expanduser('~/projects/Battle_Dinghy')]:
        if os.path.exists(os.path.join(p, 'battle_chess_logic.py')):
            BD_PATH = p
            break
if not BD_PATH:
    print("ERROR: Can't find Battle_Dinghy repo. Set BATTLE_DINGHY_PATH env var.")
    sys.exit(1)

sys.path.insert(0, BD_PATH)
from battle_chess_logic import create_new_game, apply_move, get_piece_moves
from battle_chess_image import generate_board_image

BOARDS_DIR = os.path.join(os.path.dirname(__file__), 'public', 'boards')
os.makedirs(BOARDS_DIR, exist_ok=True)

def make_id():
    time.sleep(0.01)
    return str(int(time.time() * 1000))

def render_board(game, move_num, highlight=None):
    path = generate_board_image(game, highlight_squares=highlight)
    dest = os.path.join(BOARDS_DIR, f'move_{move_num}.png')
    shutil.copy(path, dest)
    return f'/boards/move_{move_num}.png'

def find_move(game, color):
    prefix = 'W' if color == 'white' else 'B'
    direction = 1 if color == 'white' else -1
    for sq, p in game['board'].items():
        if p == prefix + 'P':
            target = f"{sq[0]}{int(sq[1]) + direction}"
            if target not in game['board'] and 1 <= int(sq[1]) + direction <= 6:
                return (sq, target)
    for sq, p in game['board'].items():
        if p[0] == prefix:
            moves = get_piece_moves(game['board'], sq, p)
            if moves:
                return (sq, moves[0])
    return None

def seed():
    users = [
        {"id": "bot1", "name": "Battle Dinghy", "handle": "battle_dinghy", "color": "#0891B2"},
        {"id": "p1", "name": "The Mayor", "handle": "TheMayorYOLO", "color": "#8B5CF6"},
        {"id": "p2", "name": "ThreadPlay", "handle": "thread_play", "color": "#EF4444"},
    ]
    game = create_new_game()
    seed_name = game['seed_lineup']
    games = [{"id": "bc1", "title": "Battle Chess", "tag": "BATTLE_CHESS",
              "status": f"Seed: {seed_name}", "description": "6x6 Total Annihilation — Fischer Random"}]
    tweets = []
    post_num = 0

    def tw(uid, text, reply_to=None, media=None):
        u = next(x for x in users if x['id'] == uid)
        t = {"id": make_id(), "gameId": "bc1", "userId": uid, "userName": u['name'],
             "userHandle": u['handle'], "userColor": u['color'], "text": text,
             "replyToId": reply_to, "media": media or [],
             "timestamp": f"2026-03-16T{10+len(tweets):02d}:00:00.000Z"}
        tweets.append(t)
        return t['id']

    wc = sum(1 for p in game['board'].values() if p[0] == 'W')
    bc = sum(1 for p in game['board'].values() if p[0] == 'B')

    # Challenge
    post_num += 1
    t1 = tw('p1', "Hey @thread_play I challenge you to a game of @battle_dinghy #battlechess")

    # Game start
    post_num += 1
    board_img = render_board(game, 0)
    t2 = tw('bot1', f"{post_num}/ ⚔️ BATTLE CHESS Game #1\n\n6x6 Total Annihilation\nSeed: {seed_name}\n\n⚪ White: @TheMayorYOLO\n⚫ Black: @thread_play\n\nW:{wc} B:{bc}\n\n@TheMayorYOLO, make your move!\n\nFormat: e2e4", reply_to=t1, media=[board_img])

    last_bot = t2
    players = [('white', 'p1', '@thread_play'), ('black', 'p2', '@TheMayorYOLO')]

    for i in range(6):
        color, mover_id, next_mention = players[i % 2]
        m = find_move(game, color)
        if not m: break
        game = apply_move(game, m[0], m[1])
        post_num += 1
        t_move = tw(mover_id, f"@battle_dinghy {m[0]}{m[1]}", reply_to=last_bot)
        post_num += 1
        board_img = render_board(game, i + 1, highlight=[m[0], m[1]])
        wc = sum(1 for p in game['board'].values() if p[0] == 'W')
        bc = sum(1 for p in game['board'].values() if p[0] == 'B')
        last_bot = tw('bot1', f"{post_num}/ ⚔️ Move {i+1}: {m[0]}→{m[1]} ✓\n\nW:{wc} B:{bc}\n\n{next_mention}, make your move!", reply_to=t_move, media=[board_img])

    store = {"games": games, "users": users, "tweets": tweets}
    with open(os.path.join(os.path.dirname(__file__), 'data', 'store.json'), 'w') as f:
        json.dump(store, f, indent=2)
    print(f"✅ Seeded: {seed_name}, {len(tweets)} tweets, {(len(tweets)-2)//2} moves")

if __name__ == '__main__':
    seed()
