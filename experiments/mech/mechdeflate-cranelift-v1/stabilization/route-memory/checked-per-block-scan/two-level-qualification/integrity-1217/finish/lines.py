"""Compare the checked in sources and a generated binding against independent baselines."""
from collections import Counter
import csv, subprocess, sys
from pathlib import Path
import io, tokenize

MECH="7ad9e1eaaf1b09ed0941826b81cd61af87dcf680"
BENCH="60bd6b345eb022713f055782e5e69244118b9315"
def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args]).decode()

def count(text,lang):
    lines=text.splitlines()
    filled={i for i,s in enumerate(lines,1) if s.strip()}
    if lang=='.py':
        code=set()
        skip=(tokenize.ENCODING,tokenize.INDENT,tokenize.DEDENT,tokenize.COMMENT,tokenize.ENDMARKER,tokenize.NL,tokenize.NEWLINE)
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type not in skip:
                code.update(range(tok.start[0],tok.end[0]+1))
        return len(filled),len(filled & code)
    if lang in ('.c','.rs','.h'):
        import re
        syntax=r'''(?s:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])'|/\*.*?\*/)|//[^\n]*'''
        def remove(m):
            token=m.group(0)
            return '\n'*token.count('\n') if token.startswith('/') else token
        code=re.sub(syntax,remove,text)
        return len(filled),sum(bool(s.strip()) for s in code.splitlines())
    return len(filled),sum(bool(s.strip()) and not s.lstrip().startswith('#') for s in lines)

def classify(path):
    if path.endswith(('.md','.csv','.tar.gz','.png','.zip','.gz','.txt')):return 'data/docs'
    if '/tests/' in path or Path(path).name.startswith(('test_','test-')) or path.endswith('_tests.rs') or '/replay-support/' in path:return 'tests'
    if '/compact_runtime/' in path:return 'runtime'
    if path.endswith(('.mcfg','.json')):return 'configuration'
    if path.startswith('libraries/mechdeflate/'):return 'codec'
    if path.startswith('libraries/'):return 'shared library'
    if path.startswith(('hosts/','src/')):return 'compiler'
    return 'benchmark harness'

def run(m,b,old,new):
    writer=csv.writer(sys.stdout)
    writer.writerow(['category','file','before_nonblank','after_nonblank','delta_nonblank','before_noncomment','after_noncomment','delta_noncomment'])
    totals={k:Counter() for k in ('codec','shared library','compiler','runtime','generated binding','configuration','tests','benchmark harness')}
    def record(group,path,x,y):
        before=count(x,Path(path).suffix)
        after=count(y,Path(path).suffix)
        vals=[before[0],after[0],after[0]-before[0],before[1],after[1],after[1]-before[1]]
        writer.writerow([group,path,*vals])
        totals[group].update(dict(enumerate(vals)))
    for repo,base in [(m,MECH),(b,BENCH)]:
        for item in git(repo,'diff','--no-renames','--name-status',base,'HEAD').splitlines():
            state,path=item.split('\t')
            k=classify(path)
            if k=='data/docs':continue
            x='' if state=='A' else git(repo,'show',base+':'+path)
            y='' if state=='D' else git(repo,'show','HEAD:'+path)
            if '/compact_runtime/' in path and '#[cfg(test)]' in y and y.count('#[cfg(test)]')==1 and y.split('#[cfg(test)]')[1].lstrip().startswith('mod tests {') and '#[cfg(test)]' not in x:
                y,tail=y.split('#[cfg(test)]')
                record('tests',path+'.tests.rs','','#[cfg(test)]'+tail)
            if path.endswith('/compact_runtime/sliding_history.rs') and '#[cfg(test)]' not in x:
                # Keep production and test-only code in the same file separate.
                first=y.index("                #[cfg(test)]")
                end=y.index("                #[cfg(not(test))]",first)
                bottom=y.index("#[cfg(test)]\nthread_local!",end)
                record('tests',path+'.tests.rs','',y[first:end]+y[bottom:])
                y=y[:first]+y[end:bottom]
            record(k,path,x,y)
    for rel in ('build/src/lib.rs','include/mechdeflate.h'):
        record('generated binding',rel,(old/rel).read_text(),(new/rel).read_text())
    for k,values in totals.items():writer.writerow([k,'TOTAL',*[values[i] for i in range(6)]])
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
