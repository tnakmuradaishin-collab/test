"""トリガミを避ける配分を計算する。

使い方:
  python3 allocate.py 1500 "ワイド8-10:4.3" "ワイド8-14:4.0" "ワイド8-4:12.8" "ワイド8-11:11.3" "3連複4-8-11:171.7"
  オプション: --safety 0.75（オッズの目減りを見込む係数。人気の組み合わせは締切までに下がりやすい）

考え方:
  どの買い目が当たっても払戻 >= 総投資 にするには、各買い目の金額 >= 総投資 / オッズ。
  全部を足すと「総投資 >= 総投資 × Σ(1/オッズ)」なので、Σ(1/オッズ) <= 1 が必要条件。
  余裕を見て、目減り後のオッズで Σ(1/オッズ) <= 0.8 程度に収まる組み合わせだけを採用する。
"""
import math
import sys


def allocate(total, bets, safety=0.75, unit=100):
    eff = {name: odds * safety for name, odds in bets}
    load = sum(1 / o for o in eff.values())
    stakes = {n: max(unit, math.ceil(total / o / unit) * unit) for n, o in eff.items()}
    used = sum(stakes.values())
    if used > total:
        return None, load, stakes
    # 余りは、オッズの高い順（払戻の伸びが大きい順）に100円ずつ配る
    rest = total - used
    order = sorted(eff, key=lambda n: -eff[n])
    i = 0
    while rest >= unit and order:
        stakes[order[i % len(order)]] += unit
        rest -= unit
        i += 1
    return stakes, load, None


def main():
    args = sys.argv[1:]
    safety = 0.75
    if "--safety" in args:
        k = args.index("--safety")
        safety = float(args[k + 1])
        del args[k:k + 2]
    total = int(args[0])
    bets = []
    for a in args[1:]:
        name, o = a.rsplit(":", 1)
        bets.append((name, float(o)))
    stakes, load, need = allocate(total, bets, safety)
    print(f"Σ(1/目減り後オッズ) = {load:.2f}（1以下なら配分可能、0.8以下が目安）")
    if stakes is None:
        print("この組み合わせではトリガミを避けられない。点数を減らすか、低オッズの買い目を外す。")
        print("必要な最低金額:", need, "合計", sum(need.values()))
        return
    for name, odds in bets:
        s = stakes[name]
        print(f"{name:14s} {s:5d}円  オッズ{odds:6.1f} → 払戻{int(s*odds):,}円（目減り時 {int(s*odds*safety):,}円）")
    print("合計", sum(stakes.values()), "円")


if __name__ == "__main__":
    main()
