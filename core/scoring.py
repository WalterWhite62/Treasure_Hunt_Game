def efficiency(par_cost, player_cost):
    best = max(player_cost, par_cost)
    return 1.0 if best <= 0 else par_cost / best


def compute_score(par_cost, player_cost, hints_used):
    """Score = 1000 x Efficiency - 100 x Hints Used (minimum 0)."""
    return max(0, round(1000 * efficiency(par_cost, player_cost)) - 100 * hints_used)


def breakdown(par_cost, player_cost, hints_used):
    eff = efficiency(par_cost, player_cost)
    return {"par": par_cost, "player": player_cost, "efficiency": eff,
            "base": round(1000 * eff), "penalty": 100 * hints_used,
            "score": compute_score(par_cost, player_cost, hints_used)}
