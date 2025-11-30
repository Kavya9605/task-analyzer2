from datetime import datetime, date
from typing import List, Dict, Any

DEFAULT_WEIGHTS = {
    "urgency": 0.35,
    "importance": 0.35,
    "effort": 0.15,
    "dependencies": 0.15
}

STRATEGY_WEIGHTS = {
    "smart_balance": DEFAULT_WEIGHTS,
    "fastest_wins": {"urgency": 0.25, "importance": 0.15, "effort": 0.45, "dependencies": 0.15},
    "high_impact": {"urgency": 0.2, "importance": 0.6, "effort": 0.1, "dependencies": 0.1},
    "deadline_driven": {"urgency": 0.7, "importance": 0.15, "effort": 0.05, "dependencies": 0.1},
}

DATE_FORMATS = ["%Y-%m-%d", "%Y/%m/%d"]

def parse_date(s):
    if not s:
        return None
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except Exception:
            continue
    return None

def detect_cycles(tasks: List[Dict[str, Any]]):
    graph = {}
    for t in tasks:
        graph[t.get("id")] = list(t.get("dependencies") or [])
    cycles = []
    visited = set()
    def dfs(node, path, seen):
        if node in path:
            idx = path.index(node)
            cycles.append(path[idx:] + [node])
            return
        if node in seen:
            return
        seen.add(node)
        path.append(node)
        for nb in graph.get(node, []):
            if nb is None:
                continue
            dfs(nb, path, seen)
        path.pop()

    for n in graph:
        dfs(n, [], set())
    return cycles

def normalize_urgency(due_date, today=None):
    today = today or date.today()
    if due_date is None:
        return 0.1
    days = (due_date - today).days
    if days < 0:
        return 1.0
    return max(0.0, min(1.0, (30.0 - days) / 30.0))

def normalize_importance(val):
    try:
        v = float(val)
    except Exception:
        return 0.5
    return max(0.0, min(1.0, (v - 1.0) / 9.0))

def normalize_effort(hours):
    if hours is None:
        return 0.5
    try:
        h = float(hours)
    except Exception:
        return 0.5
    return max(0.0, min(1.0, (10.0 - min(h, 10.0)) / 10.0))

def normalize_dependencies(task_id, tasks):
    count = 0
    for t in tasks:
        deps = t.get("dependencies") or []
        if task_id in deps:
            count += 1
    if count == 0:
        return 0.0
    return min(1.0, 0.4 * count)

def score_tasks(tasks: List[Dict[str, Any]], strategy="smart_balance", today=None):
    today = today or date.today()
    weights = STRATEGY_WEIGHTS.get(strategy, DEFAULT_WEIGHTS)
    cycles = detect_cycles(tasks)
    cycle_nodes = {n for cycle in cycles for n in cycle}
    results = []
    for t in tasks:
        tid = t.get("id")
        title = t.get("title", "<untitled>")
        due = parse_date(t.get("due_date")) if t.get("due_date") else None
        imp = t.get("importance", 5)
        est = t.get("estimated_hours", None)

        u = normalize_urgency(due, today)
        im = normalize_importance(imp)
        ef = normalize_effort(est)
        de = normalize_dependencies(tid, tasks)

        cycle_penalty = 0.2 if tid in cycle_nodes else 0.0

        raw_score = (
            u * weights["urgency"]
            + im * weights["importance"]
            + ef * weights["effort"]
            + de * weights["dependencies"]
        )
        raw_score = max(0.0, raw_score - cycle_penalty)
        score = round(raw_score * 100, 2)

        explanation = {
            "urgency": round(u, 3),
            "importance": round(im, 3),
            "effort_score": round(ef, 3),
            "dependencies": round(de, 3),
            "cycle_penalty": cycle_penalty
        }

        results.append({
            "id": tid,
            "title": title,
            "score": score,
            "explanation": explanation,
            "task": t
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return {"results": results, "cycles": cycles}

def suggest_top(tasks: List[Dict[str, Any]], strategy="smart_balance", top_n=3, today=None):
    scored = score_tasks(tasks, strategy, today)
    results = scored.get("results", [])
    suggestions = results[:top_n]
    for s in suggestions:
        expl = s["explanation"]
        reasons = []
        if expl["urgency"] >= 0.7:
            reasons.append("High urgency (due soon / past-due)")
        if expl["importance"] >= 0.7:
            reasons.append("High importance")
        if expl["effort_score"] >= 0.7:
            reasons.append("Quick win (low effort)")
        if expl["dependencies"] >= 0.4:
            reasons.append("Blocks other tasks")
        if expl["cycle_penalty"] > 0:
            reasons.append("In a dependency cycle (review dependencies)")
        s["why"] = reasons or ["Balanced score"]
    return {"suggestions": suggestions, "cycles": scored["cycles"]}
