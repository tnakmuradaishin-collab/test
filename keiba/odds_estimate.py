"""単勝オッズから馬連・馬単・ワイド・3連複の配当を推定する（Harvilleモデル）。

使い方:
  python3 odds_estimate.py "1:90.1,2:72.6,3:6.1,..." [組み合わせ...]
  組み合わせ例: umaren:6-10  umatan:10-6  wide:6-10  sanrenpuku:6-10-12
  組み合わせを省略すると、主要な候補を一覧表示する。

推定の前提:
  - 単勝オッズの逆数を正規化したものを各馬の勝率とみなす。
  - 2着・3着は残りの馬で同じ比率を使って配る（Harvilleモデル）。
  - 払戻率: 馬連・ワイド 77.5%、馬単・3連複 75%。
  - 実際のオッズとは数十%ずれることがある。購入直前に実オッズで確認すること。
"""
import itertools
import sys

PAYBACK = {"umaren": 0.775, "wide": 0.775, "umatan": 0.75, "sanrenpuku": 0.75}


def parse_win_odds(text):
    odds = {}
    for item in text.split(","):
        num, o = item.split(":")
        odds[int(num)] = float(o)
    return odds


def win_probs(odds):
    inv = {k: 1 / v for k, v in odds.items()}
    s = sum(inv.values())
    return {k: v / s for k, v in inv.items()}


def p_order(p, seq):
    """seq の順に 1着, 2着, ... となる確率。"""
    prob, rest = 1.0, 1.0
    for h in seq:
        prob *= p[h] / rest
        rest -= p[h]
    return prob


def p_exacta(p, a, b):
    return p_order(p, [a, b])


def p_quinella(p, a, b):
    return p_exacta(p, a, b) + p_exacta(p, b, a)


def p_trio(p, a, b, c):
    return sum(p_order(p, perm) for perm in itertools.permutations([a, b, c]))


def p_wide(p, a, b):
    others = [h for h in p if h not in (a, b)]
    return sum(p_trio(p, a, b, c) for c in others)


def estimate(p, kind, horses):
    if kind == "umaren":
        prob = p_quinella(p, *horses)
    elif kind == "umatan":
        prob = p_exacta(p, *horses)
    elif kind == "wide":
        prob = p_wide(p, *horses)
    elif kind == "sanrenpuku":
        prob = p_trio(p, *horses)
    else:
        raise ValueError(kind)
    return prob, max(1.0, PAYBACK[kind] / prob)


def main():
    odds = parse_win_odds(sys.argv[1])
    p = win_probs(odds)
    combos = sys.argv[2:]
    if not combos:
        top = sorted(p, key=p.get, reverse=True)[:6]
        for a, b in itertools.combinations(top, 2):
            combos += [f"umaren:{a}-{b}", f"wide:{a}-{b}", f"umatan:{a}-{b}", f"umatan:{b}-{a}"]
        for a, b, c in itertools.combinations(top, 3):
            combos.append(f"sanrenpuku:{a}-{b}-{c}")
    for c in combos:
        kind, hs = c.split(":")
        horses = [int(x) for x in hs.split("-")]
        prob, o = estimate(p, kind, horses)
        print(f"{kind:11s} {hs:9s} 推定確率 {prob*100:5.1f}%  推定オッズ {o:6.1f}倍")


if __name__ == "__main__":
    main()
