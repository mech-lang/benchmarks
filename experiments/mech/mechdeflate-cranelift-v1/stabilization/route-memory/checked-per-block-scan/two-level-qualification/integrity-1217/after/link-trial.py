from pathlib import Path
import subprocess,sys,os
from support import read,checked,require,sha,write,same,AUX
from checks import CONSUMERS
root=Path('dev-unchanged').resolve()
obj=root/'build/program.o'
lvl=root/'levels/6/program.o'
archive=root/'lib/libmechdeflate.a'
rest=[archive]
src=Path(os.environ['P'])/'checks/probe.c'
tests=Path(os.environ['M0'])/'libraries/mechdeflate/tests'
corpus=Path(os.environ['CORPUS'])
def emit(dest,stem,main,objs,extra):
 exe=dest/stem
 inputs=[main,*objs]
 identities={str(k):sha(k) for k in inputs}
 log=dest/(stem+'.map')
 args=['cc','-O2','-std=c11','-Wall','-Wextra','-Werror','-I'+str(root/'include'),'-I'+str(tests),'-Ipilot',*inputs,'-Wl,-map,'+str(log),'-liconv','-lresolv','-lz','-pthread','-o',exe]
 with (dest/(stem+'.build.log')).open('xb') as fp:subprocess.run(args,stdout=fp,stderr=subprocess.STDOUT,check=True)
 for n,h in identities.items():checked(Path(n),h)
 symbols=subprocess.check_output(['nm','-gU',exe],text=True)
 for name in ['mechdeflate_l6','mechdeflate']:
  same(symbols.count(' _mech_compact_'+name+'_v2\n'),1,'symbol')
 require(all(bytes(f) in log.read_bytes() for f in objs[:2]),'module absent from link')
 write(dest/(stem+'.json'),dict(argv=list(map(str,args)),inputs=identities,binary=sha(exe),link=sha(log),diagnostic=extra))
 return exe
def build(mode):
 dest=Path('safety-'+mode).resolve()
 dest.mkdir()
 manifest=read(root/'manifest.json')
 for n,f in [('6',lvl),('12',obj)]:checked(f,manifest['levels'][n]['module']['sha256'])
 checked(archive,manifest['archive_sha256'])
 baseline=[obj,lvl,archive]
 stack=[manifest['levels'][k]['module']['native_stack_bytes'] for k in ('6','12')]
 if mode=='tree':
  other=Path('variants/tree-trial-5').resolve()
  meta=read(other/'manifest.json')['module']
  same(meta['symbol'],manifest['levels']['12']['module']['symbol'],'symbol')
  same(meta['runtime_abi_sha256'],manifest['levels']['12']['module']['runtime_abi_sha256'],'ABI')
  body=dest/'tree.o'
  body.write_bytes(subprocess.check_output(['ar','-p',next((other/'lib').glob('*.a')),'program.o']))
  checked(body,meta['sha256'])
  stack[1]=meta['native_stack_bytes']
  treatment=[body,lvl,archive]
 elif mode=='direct':
  other=Path('direct-lib').resolve()
  approved=read(other/'manifest.json')
  treatment=[checked(other/approved['levels'][k]['object'],approved['levels'][k]['module']['sha256']) for k in ('12','6')]+[archive]
  stack=[approved['levels'][k]['module']['native_stack_bytes'] for k in ('6','12')]
 elif mode in ('demand','startup'):
  other=Path('startup-lib').resolve()
  approved=read(other/'manifest.json')
  treatment=[checked(other/approved['levels'][k]['object'],approved['levels'][k]['module']['sha256']) for k in ('12','6')]
  stack=[approved['levels'][k]['module']['native_stack_bytes'] for k in ('6','12')]
  treatment.extend([Path('host-ab1/allocator.o').resolve(),Path('worker-'+mode+'/lib.a').resolve()])
 else:raise ValueError(mode)
 control=emit(dest,'original',src,baseline,'baseline')
 trial=emit(dest,'changed',src,treatment,mode)
 args={'production-consumer':[],'bounded':[corpus/'x-ray',corpus/'xml'],'stack-boundary':[],'boundaries':stack}
 for name,source in CONSUMERS.items():
  executable=emit(dest,name,(tests if name=='production-consumer' else AUX)/source,treatment,mode)
  with (dest/(name+'.log')).open('xb') as out:subprocess.run([executable,*map(str,args[name])],cwd=dest,check=True,timeout=240,stdout=out,stderr=subprocess.STDOUT)
  print(name,'ok',flush=True)
 for level in ([6,12] if mode=='direct' else ([12] if mode=='tree' else [6])):
  subprocess.run([sys.executable,'-B','variants/stream-qualification.py',str(level),dest/('draw-'+str(level)),control,trial],check=True)
if __name__=='__main__':build(sys.argv[1])
