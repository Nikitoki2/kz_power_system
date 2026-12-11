#!/usr/bin/env python3
"""Mechanical checks for v0.3-seed, not FPF admission or engineering validation.
Run: python 09_VERIFY.py [--previous /path/to/KZPS_DPF_v0.2_seed] [--fpf /path/to/FPF-main.zip]
"""
from pathlib import Path
from fractions import Fraction
import argparse, re, zipfile, urllib.parse, hashlib

p=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--previous',type=Path)
parser.add_argument('--fpf',type=Path)
args=parser.parse_args()
ids=['GEN','NET','MNT','FOR','MET','BAL','LOS','MKT']
ids=[f'EPS-{x}.01' for x in ids]
sections=['Problem frame','Problem','Forces','Solution','Archetypal Grounding','Bias-Annotation','Conformance Checklist','Common Anti-Patterns and How to Avoid Them','Consequences','Architectural Rationale','SoTA-Echoing','Relations']
def bodies(text):
    return {m.group(1):m.group(0).strip() for m in re.finditer(r'^## (EPS-[A-Z]+\.\d+) - [^\n]+\n.*?^### \1:End\s*$', text,re.M|re.S)}

def check(ok, msg):
    if not ok: raise AssertionError(msg)
    print('PASS:',msg)
text=(p/'02_PATTERNS.md').read_text(encoding='utf-8')
b=bodies(text)
headings=re.findall(r'^## (EPS-[A-Z]+\.\d+) - ',text,re.M)
check(headings==ids and list(b)==ids,'eight unique pattern IDs in intended order')
for i,s in b.items():
    check(bool(re.search(r'^> \*\*Type:\*\* .+\n> \*\*Status:\*\* Candidate;',s,re.M)),i+' header and candidate status')
    h=re.findall(r'^### '+re.escape(i)+r':(\d+) - ([^\n]+)$',s,re.M)
    check(h==[(str(j),v) for j,v in enumerate(sections,1)] and s.endswith('### '+i+':End'),i+' canonical 12 sections and End')
    for j,v in enumerate(sections,1):
        st=s.index(f'### {i}:{j} - {v}')+len(f'### {i}:{j} - {v}')
        en=s.find('\n### '+i+':',st)
        assert en>st and s[st:en].strip(),f'{i}:{j} empty'
reader=(p/'KZ-Power-Sector-Principles-Framework.md').read_text(encoding='utf-8')
check(bodies(reader)==b,'reader and canonical pattern bodies equal')
check(reader.index('## Table of Contents')<reader.index('## Readme')<reader.index('## KZ Power Sector Architectural Reference')<reader.index('## EPS-GEN.01 -'),'reader front matter in intended order')
for f in p.glob('*.md'):
    for link in re.findall(r'\]\(([^\s)]+)\)',f.read_text(encoding='utf-8')):
        if re.match(r'^[a-zA-Z][a-zA-Z\d+.-]*:',link):continue
        path,_,anchor=link.partition('#')
        if path: assert (f.parent/urllib.parse.unquote(path)).is_file(),f'{f.name}: missing {link}'
        elif anchor: assert f'id="{anchor}"' in f.read_text(encoding='utf-8'),f'{f.name}: missing anchor {anchor}'
print('PASS: local Markdown links and reader anchors')
source=(p/'04_SOURCE_INDEX.md').read_text(encoding='utf-8')
source_ids=re.findall(r'^\| (P\d\d[a-z]?) \|',source,re.M)
check(len(source_ids)==len(set(source_ids))==23 and set(source_ids)=={f'P{x:02d}' for x in range(1,23)}|{'P19a'},'23 public-source index entries, unique IDs')
profile=(p/'03_KZ_PROFILE.md').read_text(encoding='utf-8')
for k in range(1,8): assert f'KZ-P{k:02d}' in profile
check(True,'7 KZ profile areas present')
for name in ['GEN','NET','MNT','FOR','MET','BAL','LOS','MKT']:
    check(name+'-RETURN' in b['EPS-'+name+'.01'], name+' result contract present')
if args.previous:
    old=bodies((args.previous/'02_PATTERNS.md').read_text(encoding='utf-8'))
    for k in ids[:4]:
        # prior canonical method sections 1–11 are exactly retained; section 12 is intentionally revised
        split='### '+k+':12 - Relations'
        check(old[k].split(split)[0]==b[k].split(split)[0],k+' original sections 1–11 retained byte-for-byte as text')
if args.fpf:
    commit='21e22aa1bf4ee869b829f212c303137fdbbd6422'
    with zipfile.ZipFile(args.fpf) as z:
        check(z.comment.decode().strip()==commit,'pinned archive commit')
        # Only this release's additional dependency rows. Check each referenced line is the :4 solution heading.
        part=source.split('## 4. Дополнительные и повторно используемые зависимости v0.3',1)[1].split('## 5.',1)[0]
        rows=re.findall(r'^\| ([\w.]+) - [^\n]+?https://github.com/ailev/FPF/blob/'+commit+r'/([^\s)#]+)#L(\d+)',part,re.M)
        check(len(rows)==15,'15 additional/reused FPF method dependency rows')
        for pid,encoded,line in rows:
            path='FPF-main/'+urllib.parse.unquote(encoded)
            ls=z.read(path).decode('utf-8-sig').splitlines()
            assert re.match(r'^#+\s+(?:\*\*)?'+re.escape(pid)+r':4\s*[-—–]',ls[int(line)-1]),(pid,line,ls[int(line)-1])
        print('PASS: all 15 new/reused FPF solution locators resolve to exact :4 headings')
# Synthetic arithmetic only. The logic of qualification and applicability must be reviewed separately.
check(80*Fraction(1,4)+160*Fraction(3,4)==140 and 80*Fraction(1,4)==20,'S03-M1 140 MWh and partial 20 MWh')
check(sum([40,60])==sum([50,50]) and [a-b for a,b in zip([40,60],[50,50])]==[-10,10] and 95-100==-5,'S03-B1 equal totals, different intervals, negative accounting difference')
check(100-80==20 and 2*3**2==18 and 18*2==36,'S03-L1 difference and isolated resistor arithmetic')
d=[q-pos for q,pos in zip([12,8],[10,10])]
check(2*sum(map(abs,d))==8 and 2*abs(sum(d))==0,'S03-K1 artificial settlement alternatives 8 and 0')
print('LIMIT: mechanical checks do not establish source currentness, applicability, novelty, formal E.21/DA result, safety, or measured value.')
