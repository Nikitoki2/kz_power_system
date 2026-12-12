"""Executable checks for the disclosed S07 fixture. No production inputs."""
from pathlib import Path
from itertools import product
import re

ROOT = Path(__file__).resolve().parent
HOURS = ('H1','H2','H3','H4')
PLANS = ('A','B','C')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def table(text, label):
    lines = text.splitlines()
    start, = [n for n,s in enumerate(lines) if s.startswith('| '+label+' |')]
    rows = {}
    for line in lines[start+2:]:
        if not line.startswith('|'):
            break
        key,*values = [item.strip() for item in line.split('|')[1:-1]]
        require(key not in rows, 'repeated table key')
        rows[key] = values
    return rows


def minutes(stamp):
    h,m = map(int, stamp.split(':'))
    require(0 <= h < 24 and 0 <= m < 60, 'time')
    return h*60+m


def pick(issues, cutoff, required=HOURS):
    valid = []
    for code,(inputs, issued, received, coverage) in issues.items():
        require(minutes(inputs) <= minutes(issued) <= minutes(received), 'chronology')
        keys = coverage.split(',')
        require(len(set(keys)) == len(keys), 'repeated hour')
        if minutes(received) <= minutes(cutoff) and set(required) <= set(keys):
            valid.append((minutes(issued),code))
    if not valid:
        return None
    require(len([1 for v in valid if v[0]==max(valid)[0]])==1, 'ambiguous issue')
    return max(valid)[1]


def select_change(events, cutoff):
    # Only one W, two explicit editions and an exact redelivery in this exercise.
    require(set(events)=={'J1','J2','J3'}, 'event set')
    a,b,c = (events[k] for k in ('J1','J2','J3'))
    require(a[0]==b[0]==c[0]=='W' and a[1]=='1' and b[1]==c[1]=='2', 'identity')
    require(a[4]=='исходная' and b[4]=='заменяет J1 целиком', 'replacement')
    require(b[3]==c[3] and c[4]=='точный повтор J2', 'replay')
    require(minutes(a[2]) <= minutes(b[2]) <= minutes(c[2]) <= minutes(cutoff), 'event visibility')
    return int(b[3])


def profile(d, v, base, delta, window):
    # Constant per interval, exclusive synthetic outage. No network or dispatch inference.
    loss = [delta if h in window else 0 for h in HOURS]
    available = [a-b for a,b in zip(base,loss,strict=True)]
    require(all(0<=u<=c for u,c in zip(loss,base,strict=True)), 'capacity')
    r = [None if y is None else x-y-c for x,y,c in zip(d,v,available,strict=True)]
    return loss,available,r


def summary(r):
    known = [x for x in r if x is not None]
    hours = [h for h,x in zip(HOURS,r,strict=True) if x is not None and x>0]
    return (max(0,max(known)) if known else None, ','.join(hours) or 'нет',
            len(hours), sum(max(0,x) for x in known),len(known)==len(HOURS))


def check_example(text):
    inputs = table(text,'Час')
    require(tuple(inputs)==HOURS, 'hour keys')
    require([minutes(v[0]) for v in inputs.values()]==list(range(540,780,60)), 'hour stamps')
    d,v1,v2,base,g = [list(map(int,x)) for x in list(zip(*inputs.values(),strict=True))[1:]]
    issues = table(text,'Выпуск')
    require(pick(issues,'08:30')=='V1' and pick(issues,'08:40')=='V2','availability')
    delta=select_change(table(text,'Запись'),'08:30')
    windows={k:v[0].split(',') for k,v in table(text,'План').items()}
    require(tuple(windows)==PLANS and all(len(w)==len(set(w))==2 and set(w)<=set(HOURS)
            for w in windows.values()), 'windows')
    continuous = [k for k,w in windows.items() if abs(HOURS.index(w[1])-HOURS.index(w[0]))==1]
    require(continuous==['A','B'], 'continuity')

    def evaluate(v):
        return {k:profile(d,v,base,delta,w) for k,w in windows.items()}

    original = evaluate(v1)
    require(original['A'][1]==g,'embedded outage')
    results=table(text,'Интервал')
    require(tuple(results)==HOURS, 'result keys')
    for i,h in enumerate(HOURS):
        target=[d[i]-v1[i]]+[original[k][idx][i] for idx in range(3) for k in PLANS]
        require(list(map(int,results[h]))==target,'hour '+h)
        require(original['A'][2][i]-original['B'][2][i]==original['B'][1][i]-g[i],'delta check')
    observed=table(text,'Вариант')
    require(tuple(observed)==PLANS,'plan keys')
    scoring = {k:summary(original[k][2]) for k in PLANS}
    for k,r in scoring.items():
        require(r[-1] and list(map(str,r[:-1]))==observed[k], 'score '+k)
    require([k for k in continuous if scoring[k][0]==min(scoring[t][0] for t in continuous)]==['B']
            and 'первым на проверку B' in text,'shortlist')
    updates = table(text,'Проверка')
    require(list(updates)==['U'+str(i) for i in range(1,7)],'branches')
    fresh=evaluate(v2)
    require([fresh[k][2][2] for k in PLANS]==[-2,-2,-26] and
            [summary(fresh[k][2])[0] for k in PLANS]==[9,0,0] and
            all(fresh[k][2][i]==original[k][2][i] for k in PLANS for i in (0,1,3)) and
            '−2, −2, −26' in updates['U1'][1] and '9, 0, 0' in updates['U1'][1], 'U1')
    clipped={**issues,'V1':issues['V1'][:3]+['H1,H2,H4']}
    missing=evaluate(v1[:2]+[None]+v1[3:])
    require(pick(clipped,'08:30') is None and pick(clipped,'08:30',('H1','H2','H4'))=='V1'
            and summary(missing['A'][2])==(9,'H2',1,9,False)
            and summary(missing['B'][2])==(0,'нет',0,0,False)
            and 'Полного комплекта в 08:30 нет' in updates['U2'][1], 'U2')
    require(summary([None]*4)[0] is None, 'all unknown')
    # Both windows have the same unresolved H3. Weak ranking survives that gap.
    for shared in (-9,0,3,9,20):
        require(max(9,shared) >= max(0,shared), 'shared unknown')
    limits=list(map(int,re.search(r'\[(\d+),(\d+)\]',updates['U3'][0]).groups()))
    runs=[evaluate(v1[:2]+[x]+v1[3:]) for x in limits]
    bounds=[tuple(sorted(summary(run[k][2])[0] for run in runs)) for k in PLANS]
    require(bounds==[(9,9),(0,6),(0,0)] and '[0,6]' in updates['U3'][1]
            and '[−2,6]' in updates['U3'][1], 'U3')
    require('независимых C0' in updates['U4'][1] and 'без состава' in updates['U4'][1], 'U4')
    require('отдельное сравнение' in updates['U5'][1] and 'открытыми' in updates['U5'][1], 'U5')
    zero=evaluate(v1[:3]+[0])
    require([zero[k][2][3] for k in PLANS]==[-22,2,2] and summary(zero['B'][2])==(4,'H3,H4',2,6,True)
            and '+2 МВт' in updates['U6'][1], 'U6')
    return scoring


def bench():
    # Compare two named shortcuts to the physical assumptions of these finite fixtures.
    out={}
    for rule in ('all','latest','declared'):
        bad=0
        total=0
        for c,old,new,copies,embedded in product((100,110,120,130),(0,10,20,30),(10,20,30),range(3),(0,1)):
            # old=0 denotes no prior record. Known exclusive change, no further events.
            given=c-embedded*new
            expect=c-new
            actual={'all':given-old-new*(1+copies),'latest':given-new,
                    'declared':given if embedded else given-new}[rule]
            bad+=actual!=expect
            total+=1
        out[rule]=(total,bad)
    # An independent threshold oracle: smallest uniform addition sufficient in every hour.
    total=wrong=masked=paired=0
    profiles=list(product((80,100,120),repeat=4))
    for d,c in product(profiles,profiles):
        ref=next(x for x in (0,20,40) if all(y+x>=z for y,z in zip(c,d)))
        approx=max(0,max(d)-max(c))
        direct=summary([x-y for x,y in zip(d,c)])[0]
        total+=1
        wrong+=ref!=approx
        masked+=approx==0<ref
        paired+=direct!=ref
    out['peaks']=(total,wrong,masked)
    out['hours']=(total,paired)
    # One object, 4 expected keys, each on time or late as a single version.
    bad=complete=0
    for bits,late in product(product((0,1),repeat=4),(0,1)):
        keys=','.join(h for h,b in zip(HOURS,bits) if b)
        issues={'V':['07:30','08:00','08:31' if late else '08:30',keys]}
        expected=not late and sum(bits)==4
        complete+=expected
        bad+=(pick(issues,'08:30')=='V')!=expected
    out['release']=(32,bad,complete)
    return out


def verify(docs,check,self_test=False):
    text=docs['S07.md']
    check_example(text)
    check(True,'S07: time, change, 4 rows, 3 scores, shortlist, U1-U6 (including text guards)')
    observed=bench()
    rows=table(docs['S07_COMPARISON.md'],'Тест')
    require(set(rows)==set(observed), 'bench names')
    for k,v in observed.items():
        require(tuple(map(int,rows[k][:len(v)]))==v,'benchmark '+k)
        check(True,'S07 '+k+' '+str(v))
    require(observed['hours'][1]==observed['declared'][1]==observed['release'][1]==0,'reference mismatch')
    if self_test:
        changes=[
            ('| H2 | 10:00','| H2 | 09:00','hour stamps'),
            ('| H3 | 11:00','| H2 | 11:00','repeated table key'),
            ('08:36 | H1','08:29 | H1','availability'),
            ('08:05 | H1,H2,H3,H4','08:05 | H1,H2,H4','availability'),
            ('заменяет J1 целиком','новое событие','replacement'),
            ('07:50 | 24','07:50 | 16','replay'),
            ('120 | 96 |','120 | 72 |','embedded outage'),
            ('C | H1,H4','C | H1,H2','continuity'),
            ('| -26 | -26 | -2 |','| -26 | -26 | 0 |','hour H1'),
            ('| B | 4 | H3 | 1 | 4 |','| B | 0 | H3 | 1 | 4 |','score B'),
            ('первым на проверку B','первым на проверку C','shortlist'),
            ('−2, −2, −26','−2, 0, −26','U1'),
            ('[12,20]','[12,17]','U3'),
            ('возникает +2 МВт','возникает +0 МВт','U6'),
        ]
        for old,new,expected in changes:
            require(text.count(old)==1,'fixture '+old)
            try:
                check_example(text.replace(old,new))
            except ValueError as e:
                require(str(e)==expected, (old,expected,str(e)))
            else:
                raise AssertionError('mutation missed '+old)
        check(True,f'S07: {len(changes)} controlled errors rejected for expected reasons')


if __name__=='__main__':
    print(check_example((ROOT/'S07.md').read_text(encoding='utf-8')))
    print(bench())
