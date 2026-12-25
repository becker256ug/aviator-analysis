import hashlib, hmac, random

def crash_multiplier(server_seed, nonce):
    digest = hmac.new(server_seed, str(nonce).encode(), hashlib.sha256).hexdigest()
    e = int(digest[:13], 16) / 16**13 * 100
    if e < 4:
        return 1.00
    return max(1.00, int(100 * 2**52 / (e * 2**52 - e)) / 100)

def simulate(cashout, base_bet=1.0, rounds=100_000, martingale=False):
    server_seed = random.randbytes(32)
    bankroll = 1000.0
    bet = base_bet
    peak = bankroll
    bust_round = None
    p_win = (1.00 - 0.04) / cashout

    for nonce in range(1, rounds + 1):
        if bet > bankroll:
            bust_round = nonce
            break
        m = crash_multiplier(server_seed, nonce)
        if m >= cashout:
            bankroll += bet * (cashout - 1)
            bet = base_bet if martingale else bet
        else:
            bankroll -= bet
            if martingale:
                bet = min(bet * 2, bankroll)
        peak = max(peak, bankroll)

    return {
        "cashout_target": cashout,
        "strategy": "martingale" if martingale else "flat",
        "final_bankroll": round(bankroll, 2),
        "peak_bankroll": round(peak, 2),
        "busted_at_round": bust_round,
        "theoretical_win_prob": round(p_win, 4),
    }

print(f"{'target':>7} {'strategy':>10} {'final':>10} {'peak':>10} {'bust@':>7}")
for target in (1.5, 2.0, 5.0, 10.0):
    for mg in (False, True):
        r = simulate(target, martingale=mg)
        print(f"{r['cashout_target']:>7} {r['strategy']:>10} "
              f"{r['final_bankroll']:>10} {r['peak_bankroll']:>10} "
              f"{str(r['busted_at_round'] or '-'):>7}")
