"""Executable checks for the open S05 and S06 teaching examples, not a market model.

The Markdown rows are the data. Fixed outcome phrases in S05 are editorial
contracts. They are checked literally, not interpreted by a language model.
"""
from dataclasses import dataclass
from fractions import Fraction
import re


def require(condition, label):
    if not condition:
        raise ValueError(label)


def table(text, key, label):
    """Read the one simple GFM table with this first-column heading."""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith('| ' + key + ' |')]
    require(len(starts) == 1, label + ' heading')
    start = starts[0]
    result = {}
    for line in lines[start + 2:]:
        if not line.startswith('|'):
            break
        row = [s.strip() for s in line.strip('|').split('|')]
        require(row[0] not in result, label + ' duplicate ' + row[0])
        result[row[0]] = row[1:]
    return result


def pair(values):
    return '/'.join(map(str, values))


@dataclass(frozen=True)
class Exercise:
    e: tuple
    y: tuple
    forecasts: tuple
    positions: tuple
    q: tuple
    rate: Fraction
    revised: tuple

    def scores(self, actual):
        return tuple(sum(abs(v - y) for v, y in zip(f, actual)) / len(actual)
                     for f in self.forecasts)

    def amounts(self, volumes, allowed=(True, True)):
        """Return the additive share, full R1 and full R2 in A/B order."""
        deviations = [[v - p for v, p, ok in zip(volumes, pos, allowed) if ok]
                      for pos in self.positions]
        share = pair(self.rate * sum(map(abs, d)) for d in deviations)
        if not all(allowed):
            return share, '?', '?'
        return share, share, pair(self.rate * abs(sum(d)) for d in deviations)


def check_base(text, x):
    rows = table(text, 'Результат', 'S05 base')
    losses = tuple(i - j for i, j in zip(x.e, x.y))
    a, b = x.scores(x.y)
    _, r1, r2 = x.amounts(x.q)
    require(rows['L1'][0] == f'Остатки {losses[0]},{losses[1]}; итог {sum(losses)} МВт·ч',
            'S05 base residual')
    require(rows['F1'][0] == f'MAE A={a}, B={b} МВт·ч', 'S05 base scores')
    for rule, numbers in enumerate((r1, r2), start=1):
        ca, cb = numbers.split('/')
        require(rows[f'K{rule}'][0] == f'R{rule}: A={ca}, B={cb} денежных единиц',
                f'S05 base R{rule}')


def check_s05(text):
    values = table(text, 'Запись', 'S05 inputs')

    def series(key):
        return tuple(Fraction(x) for x in values[key][:2])

    updates = table(text, 'Изменение', 'S05 updates')
    require([k.split(':')[0] for k in updates] == ['U1', 'U2', 'U3', 'U4', 'U5'],
            'S05 update set')
    (a, b, c, d, e) = updates
    match = re.fullmatch(r'U1: Y в I1 исправлено с (\d+) на (\d+) \(Y2\); независимый Q1 прежний', a)
    require(match and Fraction(match[1]) == series('Y')[0], 'U1 source')
    rate = re.search(r'Ставка в обоих искусственных правилах: (\d+) денежных', text)
    require(rate is not None, 'S05 rate')
    x = Exercise(series('E'), series('Y'), (series('A'), series('B')),
                 (series('PosA'), series('PosB')), series('Q'), Fraction(rate[1]),
                 (Fraction(match[2]), series('Y')[1]))
    check_base(text, x)
    err = pair(x.scores(x.y))
    res = sum(x.e) - sum(x.y)
    losses = tuple(i - j for i, j in zip(x.e, x.revised))
    ma, mb = x.scores(x.revised)
    _, r1, r2 = x.amounts(x.q)
    require(updates[a][0] == f'L=({losses[0]},{losses[1]}), итог {sum(losses)}; '
            f'MAE A={ma}, B={mb}. Ошибки I2 прежние.', 'U1 balance and scores')
    require(updates[a][1].startswith(f'K1={r1}, K2={r2};'), 'U1 independent Q')

    require(b == 'U2: признание Q в I1 отозвано, численные Q и Y прежние', 'U2 input')
    partial, full, net = x.amounts(x.q, (False, True))
    pa, pb = partial.split('/')
    require(full == net == '?', 'U2 missing I1')
    require(updates[b][0] == f'R1: подтверждённая в задаче часть I2 A={pa}, B={pb}; '
            'полные начисления неизвестны. R2: полный зачёт неизвестен.', 'U2 share and scope')
    require(updates[b][1].startswith(f'F1={err}, L1={res};'), 'U2 retained')
    require(c == 'U3: только R1 заменён на допустимый в упражнении R2', 'U3 input')
    na, nb = r2.split('/')
    require(len(set(r1.split('/'))) == 1 and na != nb and
            updates[c][0] == f'Начисления A={na}, B={nb}, порядок меняется с равенства на различие.',
            'U3 rule change')
    require(d == 'U4: B доставлен поздно, сформирован на прежней общей отсечке' and
            updates[d][0] == f'MAE {err} сравнима; B не мог использоваться в прежнем решении данным путём.',
            'U4 late delivery')
    require(e == 'U5: B сформирован позже на дополнительных наблюдениях' and
            updates[e][0] == f'Ошибки выпусков {err}; сравнение методов на прежней отсечке открыто.',
            'U5 later cutoff')
    return x


def check_s06(text, x):
    paths = table(text, 'Запись', 'S06 inputs')
    expected = table(text, 'Ветвь', 'S06 answers')
    keys = {'S06-' + ch for ch in 'ABCDE'}
    require(set(paths) == set(expected) == keys, 'S06 branch set')
    z = re.search(r'запись Z1 содержит (\d+) МВт', text)
    require(z is not None, 'S06 independent source')
    require(f'прежний Y1 равен {x.y[0]} МВт·ч, исправленный Y2 равен {x.revised[0]} МВт·ч' in text
            and f'Изначально Q1 равен {x.q[0]} МВт·ч' in text, 'S06 initial observations')
    inputs = {'Y1': x.y[0], 'Y2': x.revised[0], 'Z1': Fraction(z[1]), '?': x.q[0]}
    share, _, _ = x.amounts(x.q, (False, True))
    for key, fields in paths.items():
        require(len(fields) == 5, key + ' fields')
        before, after, q1, q2, rule = fields
        # Closed vocabulary of the five exercises. No inference from an absent edge.
        require((before, after) in {('Z1→Q1', 'Z1→Q1'), ('Y1→X1→Q1', 'Y2→X2→Q2'),
                                     ('?→Q1', '?→Q1')}, key + ' path')
        origin = before.split('→')[0]
        source, version = after.split('→')[0], after.split('→')[-1]
        require(inputs[origin] == x.q[0], key + ' former volume')
        relation = {'Y1': 'зависим', 'Z1': 'независим', '?': 'неизвестна'}[origin]
        require(rule in ('след', 'статус'), key + ' use')
        require((version == 'Q1' and q1 == 'признан' and q2 == 'нет') or
                (version == 'Q2' and q1 == 'отозван' and q2 in ('признан', 'ожидает')),
                key + ' version states')
        active = (q1 if version == 'Q1' else q2) == 'признан'
        ok = active and (rule == 'статус' or origin != '?')
        first = inputs[source]
        _, r1, r2 = x.amounts((first, x.q[1]), (ok, True))
        computed = [relation, str(first), 'да' if ok else 'нет', share, r1, r2]
        require(expected[key] == computed, f'{key} expected {computed}, found {expected[key]}')

    # Keep the discriminating pairs even if both input and answer are edited.
    a, b, c, d, e = [paths['S06-' + k] for k in 'ABCDE']
    require(a[0] == 'Z1→Q1' and a[-1] == 'след', 'S06-A independent witness')
    require(b[:3] == c[:3] and (b[3], c[3]) == ('признан', 'ожидает')
            and b[-1] == c[-1] == 'след', 'S06-B/C recognition contrast')
    require(d[0] == '?→Q1' and d[:-1] == e[:-1] and (d[-1], e[-1]) == ('след', 'статус'),
            'S06-D/E use contrast')
    require(f'Остаток за два интервала равен {sum(x.e)-sum(x.revised)} МВт·ч' in text
            and x.scores(x.revised)[0] == x.scores(x.revised)[1]
            and f'MAE составляет {x.scores(x.revised)[0]} МВт·ч для каждого прогноза' in text,
            'S06 physical results')


# Each triple identifies a single visible error and the expected diagnostic.
S05_ERRORS = [
    ('L=(0,1), итог 1;', 'L=(0,1), итог 9;', 'U1 balance'),
    ('K1=8/8, K2=0/8', 'K1=0/0, K2=0/0', 'U1 independent'),
    ('часть I2 A=4, B=0', 'часть I2 A=9, B=0', 'U2 share'),
    ('полные начисления неизвестны', 'полные начисления равны нулю', 'U2 share'),
    ('полный зачёт неизвестен', 'полный зачёт подтверждён', 'U2 share'),
    ('Начисления A=0, B=8', 'Начисления A=8, B=0', 'U3 rule'),
    ('B не мог использоваться в прежнем решении данным путём',
     'B мог использоваться в прежнем решении данным путём', 'U4 late'),
    ('сравнение методов на прежней отсечке открыто',
     'сравнение методов на прежней отсечке доказало превосходство B', 'U5 later'),
]
S06_ERRORS = [
    ('S06-A | независим', 'S06-A | зависим', 'S06-A expected'),
    ('S06-B | зависим | 12', 'S06-B | зависим | 10', 'S06-B expected'),
    ('S06-C | зависим | 12 | нет', 'S06-C | зависим | 12 | да', 'S06-C expected'),
    ('S06-D | неизвестна', 'S06-D | независим', 'S06-D expected'),
    ('S06-E | неизвестна | 10 | да', 'S06-E | неизвестна | 10 | нет', 'S06-E expected'),
    ('отозван | ожидает | след', 'отозван | признан | след', 'S06-C expected'),
    ('S06-D | ?→Q1 | ?→Q1 | признан | нет | след',
     'S06-D | ?→Q1 | ?→Q1 | признан | нет | статус', 'S06-D expected'),
    ('S06-B | зависим | 12 | да | 4/0 | 4/4 | 4/4',
     'S06-B | зависим | 12 | да | 4/0 | 4/4 | 8/8', 'S06-B expected'),
]


def probe(text, mutations, validate):
    validate(text)
    for old, new, diagnostic in mutations:
        require(text.count(old) == 1, 'Ambiguous or missing test input: ' + old)
        try:
            validate(text.replace(old, new, 1))
        except ValueError as error:
            if not str(error).startswith(diagnostic):
                raise
        else:
            raise AssertionError('Accepted a changed answer: ' + new)


def verify(docs, check, self_test=False):
    case, trace = docs['WORKED_CASE.md'], docs['S06.md']
    exercise = check_s05(case)
    check(True, 'S05 baseline: residual, MAE and both published rules')
    check(True, 'S05 U1-U5: corrections, partial calculation, recognition, rules and timing')
    check_s06(trace, exercise)
    check(True, 'S06 A-E: source paths, scope of recognition and full vs partial results')
    if self_test:
        probe(case, S05_ERRORS, check_s05)
        check(True, f'S05: {len(S05_ERRORS)} injected errors rejected with expected diagnostics')
        probe(trace, S06_ERRORS, lambda text: check_s06(text, exercise))
        check(True, f'S06: {len(S06_ERRORS)} injected errors rejected with expected diagnostics')
