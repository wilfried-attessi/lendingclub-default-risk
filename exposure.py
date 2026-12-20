"""Illustrate rate versus scale with fictional, equal-size loans within each grade."""
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Segment:
    grade: str
    count: int
    events: int
    balance: int  # total outstanding dollars across this segment


def compare(segments, severity=Decimal("0.65")):
    """Use one balance-weighted portfolio reference rate for all segments."""
    segments = list(segments)
    if not segments or not 0 <= severity <= 1:
        raise ValueError("Need segments and a loss fraction in [0, 1]")
    if len({s.grade for s in segments}) != len(segments):
        raise ValueError("Duplicate segment")
    rows = []
    for s in segments:
        if any(type(v) is not int for v in (s.count,s.events,s.balance)):
            raise ValueError('Expected integer counts and balances')
        if s.count <= 0 or s.balance <= 0 or not 0 <= s.events <= s.count:
            raise ValueError('Invalid segment totals')
        rows.append((s, Decimal(s.events)/s.count))
    ref = sum(s.balance * rate for s,rate in rows)/sum(s.balance for s in segments)
    lgd = Decimal(str(severity))
    return [(s.grade, rate, rate*s.balance*lgd, (rate-ref)*s.balance*lgd)
            for s,rate in rows]


def example():
    return [Segment('A',5000,150,50000000),Segment('D',2200,550,22000000),
            Segment('G',100,50,1000000)]


if __name__ == '__main__':
    print('Synthetic segments | rate | modelled loss | difference from benchmark')
    for grade,rate,amount,delta in compare(example()):
        print(f'{grade}   {rate:.1%}   ${amount:,.0f}   {delta:+,.0f} USD')
