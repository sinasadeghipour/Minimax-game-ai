"""Student AI Template — Neon Hunt"""

STUDENT_ID = "4042363051"
STUDENT_ID_2 = "4032363161"

from math import inf
from heapq import heappush, heappop
from neon_hunt.config import AGENT_PLAYER, AGENT_MONSTER
from neon_hunt.engine import bfs_distance, escape_routes, pos_after
from neon_hunt.ai.student_support import get_possible_moves, apply_move, is_terminal

_ACTUAL_GAME_HISTORY = {}
_LAST_EVAL_TURN = -1


def smart_distance(state):
    """
     (Threat-Aware Routing):
    """
    m_r, m_c = state.monster

    def get_cost(r, c):
        dist = abs(r - m_r) + abs(c - m_c)
        if dist == 0: return 9999
        if dist == 1: return 100
        if dist == 2: return 20
        return 1

    pq = [(0, state.player)]
    visited = set()

    while pq:
        d, curr = heappop(pq)

        if curr == state.exit:
            return d

        if curr in visited:
            continue
        visited.add(curr)

        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (curr[0] + dr, curr[1] + dc)
            if 0 <= nxt[0] < state.rows and 0 <= nxt[1] < state.cols and nxt not in state.walls:
                if nxt not in visited:
                    heappush(pq, (d + get_cost(nxt[0], nxt[1]), nxt))

    return 9999


def evaluate(state):
    term = is_terminal(state)
    if term == "PLAYER_WIN": return 100000.0 - (state.turn_count * 10.0)
    if term == "MONSTER_WIN": return -100000.0 + (state.turn_count * 10.0)

    s_dist = smart_distance(state)
    d_monster = bfs_distance(state, state.player, state.monster)
    routes = escape_routes(state, state.player)

    score = 0.0

    score -= 10.0 * s_dist

    if d_monster <= 1:
        score -= 1000.0
    elif d_monster <= 3:
        score += 10.0 * d_monster

    score += 5.0 * routes

    if state.player in _ACTUAL_GAME_HISTORY.values():
        score -= 40.0

    return float(score)


def minimax(state, depth, maximizing_player, stats=None, p_path=None):
    if stats is not None: stats["states_explored"] = stats.get("states_explored", 0) + 1
    if is_terminal(state) != "ONGOING" or depth == 0: return evaluate(state)

    if p_path is None: p_path = {state.player}

    agent = AGENT_PLAYER if maximizing_player else AGENT_MONSTER
    moves = get_possible_moves(state, agent)
    if not moves: return evaluate(state)

    if maximizing_player:
        val = -inf
        for m in moves:
            ns = apply_move(state, m, agent)
            if ns.player in p_path:
                v = -50000.0
            else:
                new_path = p_path | {ns.player}
                v = minimax(ns, depth - 1, False, stats, new_path)
            val = max(val, v)
        return val
    else:
        val = inf
        for m in moves:
            ns = apply_move(state, m, agent)
            val = min(val, minimax(ns, depth - 1, True, stats, p_path))
        return val


def alpha_beta(state, depth, alpha, beta, maximizing_player, stats=None, p_path=None):
    if stats is not None: stats["states_explored"] = stats.get("states_explored", 0) + 1
    if is_terminal(state) != "ONGOING" or depth == 0: return evaluate(state)

    if p_path is None: p_path = {state.player}

    agent = AGENT_PLAYER if maximizing_player else AGENT_MONSTER
    moves = get_possible_moves(state, agent)
    if not moves: return evaluate(state)

    if maximizing_player:
        val = -inf
        for m in moves:
            ns = apply_move(state, m, agent)
            if ns.player in p_path:
                v = -50000.0
            else:
                new_path = p_path | {ns.player}
                v = alpha_beta(ns, depth - 1, alpha, beta, False, stats, new_path)
            val = max(val, v)
            alpha = max(alpha, val)
            if alpha >= beta:
                if stats is not None: stats["pruned_branches"] = stats.get("pruned_branches", 0) + 1
                break
        return val
    else:
        val = inf
        for m in moves:
            ns = apply_move(state, m, agent)
            v = alpha_beta(ns, depth - 1, alpha, beta, True, stats, p_path)
            val = min(val, v)
            beta = min(beta, val)
            if alpha >= beta:
                if stats is not None: stats["pruned_branches"] = stats.get("pruned_branches", 0) + 1
                break
        return val


def choose_player_move(state, depth, use_alpha_beta=True):
    moves = get_possible_moves(state, AGENT_PLAYER)
    if not moves:
        return {"best_move": None, "scores": {}, "states_explored": 0, "pruned_branches": 0, "principal_variation": []}

    for m in moves:
        ns = apply_move(state, m, AGENT_PLAYER)
        if is_terminal(ns) == "PLAYER_WIN":
            return {"best_move": m, "scores": {m: 100000.0}, "states_explored": 1, "pruned_branches": 0,
                    "principal_variation": []}

    stats = {"states_explored": 0, "pruned_branches": 0}
    scores = {}
    best_move = None
    best_score = -inf

    p_path = {state.player}

    for m in moves:
        ns = apply_move(state, m, AGENT_PLAYER)
        if use_alpha_beta:
            val = alpha_beta(ns, depth - 1, -inf, inf, False, stats, p_path | {ns.player})
        else:
            val = minimax(ns, depth - 1, False, stats, p_path | {ns.player})

        scores[m] = val
        if val > best_score:
            best_score = val
            best_move = m

    global _ACTUAL_GAME_HISTORY, _LAST_EVAL_TURN
    if state.turn_count < _LAST_EVAL_TURN or state.turn_count == 0:
        _ACTUAL_GAME_HISTORY.clear()
    _LAST_EVAL_TURN = state.turn_count

    if best_move:
        _ACTUAL_GAME_HISTORY[state.turn_count] = state.player
        for t in list(_ACTUAL_GAME_HISTORY.keys()):
            if t < state.turn_count - 10:
                del _ACTUAL_GAME_HISTORY[t]

    return {
        "best_move": best_move,
        "scores": scores,
        "states_explored": stats["states_explored"],
        "pruned_branches": stats["pruned_branches"],
        "principal_variation": []
    }
