import argparse
import hashlib
import hmac
import math
import secrets


def crash_multiplier(server_seed, client_seed, nonce, edge=0.04):
    message = f"{client_seed}:{nonce}".encode()

    digest = hmac.new(
        server_seed.encode(),
        message,
        hashlib.sha256
    ).hexdigest()

    h = int(digest[:13], 16)
    scale = 2**52

    return max(
        1.0,
        math.floor(100 * (1 - edge) * scale / (scale - h)) / 100
    )


def simulate(
    crashes,
    cashout,
    base_bet,
    starting_bankroll,
    martingale=False
):
    bankroll = starting_bankroll
    peak = bankroll
    total_wins = 0
    total_losses = 0
    total_staked = 0.0
    bet = base_bet
    bust_round = None

    for nonce, multiplier in enumerate(crashes, start=1):

        if bankroll < bet or bankroll <= 0:
            bust_round = nonce
            break

        total_staked += bet

        if multiplier >= cashout:
            bankroll += bet * (cashout - 1)
            total_wins += 1

            if martingale:
                bet = base_bet
        else:
            bankroll -= bet
            total_losses += 1

            if martingale:
                bet = min(bet * 2, bankroll)

        peak = max(peak, bankroll)

    return {
        "target": cashout,
        "strategy": "Martingale" if martingale else "Flat",
        "final": round(bankroll, 2),
        "peak": round(peak, 2),
        "profit": round(bankroll - starting_bankroll, 2),
        "wins": total_wins,
        "losses": total_losses,
        "rounds_played": total_wins + total_losses,
        "total_staked": round(total_staked, 2),
        "bust": bust_round
    }


def main():
    parser = argparse.ArgumentParser(
        description="Aviator-style crash strategy simulator"
    )

    parser.add_argument("--rounds", type=int, default=10000)
    parser.add_argument("--bankroll", type=float, default=1000)
    parser.add_argument("--bet", type=float, default=1)
    parser.add_argument("--targets", default="1.5,2,5,10")
    parser.add_argument("--edge", type=float, default=0.04)
    parser.add_argument("--server-seed")
    parser.add_argument("--client-seed", default="simulation-client")

    args = parser.parse_args()

    if args.rounds < 1:
        parser.error("Rounds must be at least 1.")

    if args.bankroll <= 0 or args.bet <= 0:
        parser.error("Bankroll and bet must be positive.")

    if args.bet > args.bankroll:
        parser.error("Base bet cannot exceed starting bankroll.")

    if not 0 <= args.edge < 1:
        parser.error("Edge must be between 0 and 1.")

    try:
        targets = [float(x.strip()) for x in args.targets.split(",")]
    except ValueError:
        parser.error("Targets must be comma-separated numbers.")

    if not targets or any(x <= 1 for x in targets):
        parser.error("Every cashout target must be greater than 1.")

    server_seed = (
        args.server_seed.encode()
        if args.server_seed
        else secrets.token_hex(32)
    )

    commitment = hashlib.sha256(server_seed.encode()).hexdigest()

    print("\n==========================================")
    print("       AVIATOR SIMULATION ENGINE")
    print("==========================================")

    print(f"Starting bankroll : {args.bankroll:.2f}")
    print(f"Base bet          : {args.bet:.2f}")
    print(f"Rounds requested  : {args.rounds:,}")
    print(f"House edge        : {args.edge:.2%}")
    print(f"Targets           : {targets}")
    print(f"Commitment        : {commitment}")

    # Generate one common sequence for all strategy comparisons.
    crashes = [
        crash_multiplier(
            server_seed,
            args.client_seed,
            nonce,
            args.edge
        )
        for nonce in range(1, args.rounds + 1)
    ]

    results = []

    for target in targets:
        for martingale in (False, True):
            results.append(
                simulate(
                    crashes,
                    target,
                    args.bet,
                    args.bankroll,
                    martingale
                )
            )

    print("\n================ RESULTS =================")

    header = (
        f"{'Target':>7} {'Strategy':>12} {'Final':>12} "
        f"{'Peak':>12} {'Profit':>12} {'Wins':>8} "
        f"{'Losses':>8} {'Bust@':>8}"
    )

    print(header)
    print("-" * len(header))

    for r in results:
        print(
            f"{r['target']:>7.2f} "
            f"{r['strategy']:>12} "
            f"{r['final']:>12.2f} "
            f"{r['peak']:>12.2f} "
            f"{r['profit']:>12.2f} "
            f"{r['wins']:>8} "
            f"{r['losses']:>8} "
            f"{str(r['bust'] or '-'):>8}"
        )

    print("\n============= SUMMARY =============")

    for r in results:
        print(
            f"{r['strategy']} at {r['target']}x: "
            f"Played {r['rounds_played']}, "
            f"Profit {r['profit']:.2f}, "
            f"Total staked {r['total_staked']:.2f}"
        )

    print("\n============= REPRODUCIBILITY =============")
    print("Server seed:", server_seed)
    print("Client seed:", args.client_seed)
    print("Commitment:", commitment)

    print("\nSimulation complete.")
    print("These are simulated results, not live Aviator results.")


if __name__ == "__main__":
    main()
