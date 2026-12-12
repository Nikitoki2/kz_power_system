#!/usr/bin/env python3
"""Mechanical publication and published-example checks, not methodological admission.
Usage: python 09_VERIFY.py [--fpf /path/to/pinned.zip] [--self-test]
"""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
import argparse, re, runpy, unicodedata, urllib.parse, zipfile

ROOT = Path(__file__).resolve().parent
PIN = '21e22aa1bf4ee869b829f212c303137fdbbd6422'
IDS = ['EPS-'+x+'.01' for x in ['GEN','NET','MNT','FOR','MET','BAL','LOS','MKT']]
CURRENT = IDS + ['EPS-MNT.02','EPS-PLN.01']
SECTIONS = ['Problem frame','Problem','Forces','Solution','Archetypal Grounding','Bias-Annotation','Conformance Checklist','Common Anti-Patterns and How to Avoid Them','Consequences','Architectural Rationale','SoTA-Echoing','Relations']

def check(ok, msg):
    if not ok:
        raise AssertionError(msg)
    print('PASS:', msg)

def plain(s):
    # The corpus uses ATX headings. Ignore fenced examples, not the actual publication.
    return re.sub(r'^(\x60{3,}|~{3,})[^\n]*\n[\s\S]*?^\1[ \t]*$', '', s, flags=re.M)

def slug(s):
    return ''.join(c for c in s.lower() if c in ' _-' or unicodedata.category(c)[0] in 'LN').replace(' ', '-')

def anchors(s):
    found=set()
    for h in re.findall(r'^#{1,6}\s+(.+?)\s*$', plain(s), re.M):
        base=slug(h); a=base; n=0
        while a in found:
            n+=1; a=f'{base}-{n}'
        found.add(a)
    return found

def bodies(s):
    return {m[1]:m[0].strip() for m in re.finditer(r'^## (EPS-[A-Z]+\.\d+) - [^\n]+\n.*?^### \1:End[ \t]*$', s, re.M|re.S)}

def cells(line):
    # A literal pipe inside code/math still splits a GFM cell unless escaped.
    return [x.strip() for x in re.split(r'(?<!\\)\|', line)[1:-1]]

def row(s, label):
    matches=[cells(l) for l in s.splitlines() if l.startswith('| '+label+' |')]
    assert len(matches)==1, (label, len(matches))
    return matches[0]

def number(s): return F(s.strip().replace(',', '.'))
def vector(s): return [number(x) for x in s.split(',')]

def verify_reader(docs, reader):
    # The historical single-file edition is frozen at v0.4. The new edition
    # uses linked pages. Each pattern gains a rule, an example and a check.
    baseline = bodies(reader)
    current = bodies(docs['02_PATTERNS.md'])
    check(list(baseline) == IDS and 'Редакция v0.4-seed' in reader,
          'archived reader: v0.4-seed and eight baseline patterns')
    for start,end in [('#### EPS-FOR.01:4.3 - ',5),('**F-покрытие.**',6),('**FOR-C8.**',8)]:
        body = current['EPS-FOR.01']
        assert body.count(start)==1, start
        i=body.index(start)
        j=body.index('### EPS-FOR.01:'+str(end)+' - ',i)
        current['EPS-FOR.01']=body[:i]+body[j:]
    restored = '\n\n'.join(current[pid] for pid in IDS)
    check(sha256(restored.encode()).hexdigest()=='a6b51b6ce133bb35c204085a8dc2515f3379e55867403df5efbe85bae4ad2252',
          'v0.4.1 eight bodies preserved except three additive FOR sections')
    for pid in IDS:
        paragraphs = current[pid].split('\n\n')
        for section in (5, 6, 8):
            pos = next(i for i, p in enumerate(paragraphs)
                       if p.startswith(f'### {pid}:{section} - '))
            addition = paragraphs.pop(pos - 1)
            assert addition.startswith('**') and addition not in baseline[pid], (pid, section)
        assert '\n\n'.join(paragraphs) == baseline[pid], pid
    check(True, 'eight patterns preserve the baseline and extend sections 4, 5 and 7')
    front = docs['README.md']
    for name in ('README.md', 'S07.md', 'PLANNING_GUIDE.md','S07_COMPARISON.md',
                 '04_SOURCE_INDEX.md','07_CHECK_REPORT.md','01_ARCHITECTURE.md'):
        assert 'v0.5-seed' in ' '.join(docs[name].splitlines()[:4]), name
    for name in ('COMPACT_GUIDE.md', 'WORKED_CASE.md', 'S06.md'):
        assert 'v0.4.1-seed' in ' '.join(docs[name].splitlines()[:4]), name
    for target in ('S07.md','S07_COMPARISON.md','PLANNING_GUIDE.md','S06.md', 'WORKED_CASE.md', '02_PATTERNS.md', 'COMPACT_GUIDE.md',
                   '01_ARCHITECTURE.md', 'PILOT_PROTOCOL.md', '07_CHECK_REPORT.md'):
        assert f']({target})' in front, target
    check('Поправка к § 12.2' in front and 'S01–S07' in front,
          'v0.5-seed navigation, revision rule and pilot scope')


def verify_review_sources(source, z, root):
    part = source.split('## 6. Пересмотр зависимостей', 1)[1].split('## 7.',1)[0]
    rows = [cells(l) for l in part.splitlines() if l.startswith('| SIE.')]
    assert [r[0] for r in rows] == ['SIE.7', 'SIE.10', 'SIE.11']
    prefix = 'https://github.com/ailev/FPF/blob/' + PIN + '/'
    for pid, links, _ in rows:
        urls = re.findall(r'\]\(([^)]+)\)', links)
        assert len(urls) == 2, pid
        for url, section in zip(urls, (4, 7)):
            assert url.startswith(prefix), (pid, url)
            path, lines = url[len(prefix):].split('?plain=1#L')
            data = z.read(root + '/' + urllib.parse.unquote(path)).decode('utf-8-sig').splitlines()
            numbers = [int(v) for v in lines.split('-L')]
            assert data[numbers[0]-1].startswith(f'### {pid}:{section} - '), (pid, lines)
            if section == 4:
                assert len(numbers) == 2 and data[numbers[1]].startswith(f'### {pid}:5 - '), pid
    check(True, 'SIE.7, SIE.10, SIE.11 solutions and checklists match pinned archive')
    add=source.split('## 7. Основания дополнения',1)[1]
    rows=[cells(l) for l in add.splitlines() if l.startswith(('| OPS.','| MNT.','| SIE.'))]
    assert [r[0] for r in rows]==['SIE.5','MNT.15','OPS.10','OPS.11.1']
    for pid,links,_ in rows:
        urls = re.findall(r'\]\(([^)]+)\)',links)
        assert len(urls)==2
        for sec,url in zip((4,7),urls):
            assert url.startswith(prefix)
            path,ln=url[len(prefix):].split('?plain=1#L')
            data=z.read(root+'/'+urllib.parse.unquote(path)).decode('utf-8-sig').splitlines()
            assert data[int(ln)-1].startswith(f'### {pid}:{sec} - ')
    core=z.read(root+'/FPF-Spec.md').decode('utf-8-sig').splitlines()
    assert 'FPF-Spec.md?plain=1#L99430-L99455' in add
    for n,sec in [(99430,4),(99444,5)]:
        assert core[n-1].startswith(f'#### E.4.CM:4.{sec} - ')
    check(True,'v0.5 FPF: four method pairs and E.4.CM 4.4-4.5')


def main():
    if not __debug__:
        raise SystemExit('Run without -O or -OO. Assertions are required.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fpf', type=Path)
    parser.add_argument('--self-test', action='store_true', help='also inject controlled S05/S06/S07 errors in memory')
    args=parser.parse_args()
    docs={f.name:f.read_text(encoding='utf-8') for f in ROOT.glob('*.md')}
    pat=docs['02_PATTERNS.md']; reader=docs['KZ-Power-Sector-Principles-Framework.md']; b=bodies(pat)
    check(list(b)==CURRENT and re.findall(r'^## (EPS-[A-Z]+\.\d+) - ',pat,re.M)==CURRENT,'ten unique pattern IDs')
    for pid, body in b.items():
        h=re.findall(r'^### '+re.escape(pid)+r':(\d+) - ([^\n]+)$',body,re.M)
        assert h==[(str(i),v) for i,v in enumerate(SECTIONS,1)], pid
        assert re.search(r'^> \*\*Type:\*\* .+\n> \*\*Status:\*\* Candidate;',body,re.M),pid
    check(True,'canonical 12 sections, header and End in all ten patterns')
    check(reader.index('## Table of Contents')<reader.index('## Readme')<reader.index('## KZ Power Sector Architectural Reference')<reader.index('## EPS-GEN.01 -'),'reader section order')
    verify_reader(docs, reader)
    for name,s in docs.items():
        content=plain(s)
        assert not re.search(r'<(?:a|div|span|table|br)\b|<!--',content,re.I),name+' raw HTML'
        width=None
        for i,line in enumerate(content.splitlines(),1):
            if line.startswith('|') and line.endswith('|'):
                count=len(cells(line))
                if width is None:width=count
                assert width==count,(name,i,width,count)
            else:width=None
        for link in re.findall(r'\]\(([^\s)]+)\)',content):
            if re.match(r'^[a-zA-Z][a-zA-Z\d+.-]*:',link):continue
            path,_,fragment=link.partition('#')
            target=(ROOT/urllib.parse.unquote(path)) if path else ROOT/name
            assert target.is_file(),(name,link)
            if fragment:
                assert urllib.parse.unquote(fragment) in anchors(target.read_text(encoding='utf-8')),(name,link)
    check(True,'Markdown table widths, local files and heading anchors')
    source=docs['04_SOURCE_INDEX.md']; profile=docs['03_KZ_PROFILE.md']
    source_ids=re.findall(r'^\| (P\d\d[a-z]?) \|',source,re.M)
    check(len(source_ids)==len(set(source_ids))==23,'23 distinct public-source entries')
    check(all('KZ-P%02d'%i in profile for i in range(1,8)) and not re.search(r'KZ-P\d\d/(?:P)?\d\d',profile),'seven explicit KZ profile codes')
    check(all(pid[4:7]+'-RETURN' in b[pid] for pid in IDS),'eight result contracts')
    for pid,form,key in [('EPS-MNT.02','MNT2-RETURN','M2'),('EPS-PLN.01','PLN-RETURN','PL')]:
        check(form in b[pid] and all(key+'-C'+str(n) in b[pid] for n in range(1,7)),pid+' contract and checks')
    if args.fpf:
        with zipfile.ZipFile(args.fpf) as z:
            check(z.comment.decode().strip()==PIN,'pinned archive commit')
            roots={n.split('/')[0] for n in z.namelist() if '/' in n}
            assert len(roots)==1,roots
            root=next(iter(roots))
            part=source.split('## 4. Дополнительные и повторно используемые зависимости v0.3',1)[1].split('## 5.',1)[0]
            rows=re.findall(r'^\| ([\w.]+) - [^\n]+?https://github.com/ailev/FPF/blob/'+PIN+r'/([^\s)#]+)#L(\d+)',part,re.M)
            check(len(rows)==15,'15 additional/reused FPF dependency rows')
            for pid,encoded,line in rows:
                ls=z.read(root+'/'+urllib.parse.unquote(encoded)).decode('utf-8-sig').splitlines()
                assert re.match(r'^#+\s+(?:\*\*)?'+re.escape(pid)+r':4\s*[-—–]',ls[int(line)-1]),(pid,line)
            check(True,'15 FPF solution locators resolve from actual archive root')
            verify_review_sources(source, z, root)
    else:
        print('SKIP: pinned FPF archive not provided (--fpf).')
    # Parse published examples and check their published expected answers, not hidden constants alone.
    _,inp,out=row(docs['05_PILOT.md'],'S03-K1')
    pos=vector(re.search(r'Pos\s*=\s*\(([^)]+)\)',inp)[1]); q=vector(re.search(r'Q\s*=\s*\(([^)]+)\)',inp)[1])
    rate=number(re.search(r'Ставка — ([\d.,]+) денежные',inp)[1]); d=[a-b for a,b in zip(q,pos)]
    assert len(q)==len(pos)
    separate=rate*sum(map(abs,d)); netted=rate*abs(sum(d))
    expected=re.search(r'По первому правилу ([\d.,]+), по второму ([\d.,]+)',out)
    check(expected is not None and [separate,netted]==[number(expected[1]),number(expected[2])],'S03-K1 published inputs and both answers')
    cases=docs['R1_R3_CASES.md']; answers=docs['PILOT_RESULTS.md']; r3=next(l for l in answers.splitlines() if l.startswith('| R3.'))
    def nums(label):
        l=next(l for l in cases.splitlines() if l.startswith('| '+label+':'))
        return [number(v) for v in cells(l)[1:]]
    y=nums('R3-Y'); f0=nums('R3-F0'); f1=nums('R3-F1'); p0=nums('R3-P0'); p1=nums('R3-P1'); q=nums('R3-Q')
    timely=next(l for l in cases.splitlines() if l.startswith('| R3-T:'))
    inds=[i for i,v in enumerate(cells(timely)[1:]) if v=='да']
    assert len(y)==len(f0)==len(f1)==len(p0)==len(p1)==len(q) and inds
    mae=lambda f:sum(abs(f[i]-y[i]) for i in inds)/len(inds)
    cost_rate=number(re.search(r'условный расход для позиции P равен ([\d.,]+) условным',cases)[1])
    extra=number(re.search(r'добавочная стоимость нового подхода ([\d.,]+) у.д.е.',cases)[1])
    costs=[cost_rate*sum(abs(a-b) for a,b in zip(q,p)) for p in (p0,p1)]
    m=re.search(r'([\d.,]+) → ([\d.,]+) МВт·ч, условный чистый результат ([−-]?[\d.,]+)',r3)
    assert m is not None
    check([mae(f0),mae(f1),costs[0]-costs[1]-extra]==[number(m[1]),number(m[2]),number(m[3].replace('−','-'))],'R3 published data, MAE and net conditional result')
    check(len(re.findall(r'^\| R[123]\.\d \|',docs['R1_R3_RUBRIC.md'],re.M))==18,'18 historical review criteria present')
    check(len(re.findall(r'^\| E\d+ \|',docs['R4_CASES.md'],re.M))==10,'10 historical R4 criteria present')
    revision = runpy.run_path(str(ROOT / 'revision_checks.py'))
    revision['verify'](docs, check, args.self_test)

    planning = runpy.run_path(str(ROOT/'planning_checks.py'))
    planning['verify'](docs,check,args.self_test)
    print('LIMIT: these checks do not establish independent performance, adequacy, source currentness or engineering validity.')

if __name__=='__main__':main()
