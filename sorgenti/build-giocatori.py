import re,sys
club=open(sys.argv[1],encoding='utf-8').read(); src=open(sys.argv[2],encoding='utf-8').read()
stile=club[club.index('<style>')+7:club.index('</style>')].strip()
lines=club.split('\n')
def funz(n):
    for i,l in enumerate(lines):
        if l.startswith(f'function {n}('):
            if l.rstrip().endswith('}') and l.count('{')==l.count('}'): return l
            j=i
            while lines[j]!='}': j+=1
            return '\n'.join(lines[i:j+1])
    raise Exception(n)
def cost(n):
    for i,l in enumerate(lines):
        if l.startswith(f'const {n} ='):
            if l.rstrip().endswith(';'): return l
            j=i
            while not lines[j].startswith('};'): j+=1
            return '\n'.join(lines[i:j+1])
    raise Exception(n)
assert 'input[type=text],' in stile
stile=stile.replace('input[type=text],','input[type=text],input[type=password],',1)
src=src.replace('/*@STILE@*/',stile)
src=re.sub(r'//@COPIA:([^@]*)@',lambda m:'\n'.join(funz(n) for n in m.group(1).split(',')),src)
src=re.sub(r'//@COSTANTI:([^@]*)@',lambda m:'\n'.join(cost(n) for n in m.group(1).split(',')),src)
open(sys.argv[3],'w',encoding='utf-8').write(src)
