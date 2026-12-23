"""Link timing-only hosts around unchanged native objects.

The child clock starts after host preparation and ends after output completion.
These probes measure compiled execution, including program I/O, separately from
launch-to-exit observations. They do not execute the resident interpreter.
"""
from pathlib import Path
import argparse
import json
import subprocess
import shutil
from lean_run import sha,atom
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('build', type=Path, help='complete native build directory')
parser.add_argument('destination', type=Path, help='new timing-host directory')
args = parser.parse_args()
build = args.build.resolve()
out = args.destination.resolve()
out.mkdir(parents=True, exist_ok=True)
if (out / 'probes.json').exists():
    raise ValueError('Expected a new timing-host destination')
base = json.loads((build / 'build.json').read_text())
programs={}
for b,p in base['programs'].items():
 source=build/b
 dest=out/b;dest.mkdir(exist_ok=False);(dest/'src').mkdir()
 if (source/'main.c').is_file():
  text=(source/'main.c').read_text()
  if 'void mech_turns(' in text:
   text=text.replace('  mech_observe(state, output);','  struct timespec resident_start, resident_finish;\n  clock_gettime(CLOCK_MONOTONIC, &resident_start);\n  mech_observe(state, output);',1)
   text=text.replace('  if (getenv("MECH_DUMP_STATE")) {','  fflush(stdout);\n  clock_gettime(CLOCK_MONOTONIC, &resident_finish);\n  fprintf(stderr,"MECH_AOT_EXECUTION_SECONDS %.9f\\n", (resident_finish.tv_sec-resident_start.tv_sec)+(resident_finish.tv_nsec-resident_start.tv_nsec)*1e-9);\n  if (getenv("MECH_DUMP_STATE")) {',1)
  else:
   text=text.replace('#include <errno.h>','#include <time.h>\n#include <errno.h>',1)
   text=text.replace('  image=calloc','  struct timespec resident_start, resident_finish;\n  clock_gettime(CLOCK_MONOTONIC, &resident_start);\n  image=calloc',1)
   text=text.replace('  free(workers);free(image);return 0;','  clock_gettime(CLOCK_MONOTONIC, &resident_finish);\n  fprintf(stderr,"MECH_AOT_EXECUTION_SECONDS %.9f\\n", (resident_finish.tv_sec-resident_start.tv_sec)+(resident_finish.tv_nsec-resident_start.tv_nsec)*1e-9);\n  free(workers);free(image);return 0;',1)
  path=dest/'probe.c';path.write_text(text)
  link=list(p['link']);link[link.index(str(source/'main.c'))]=str(path);link[-1]=str(dest/'app')
  boundary='after argument and initial-state preparation through final output flush; includes work allocation, worker scheduling and computation'
 else:
  text=(source/'src/main.rs').read_text()
  if 'mech_control_entry' in text:
   text=text.replace('fn main(){','''static EXECUTION_START: std::sync::OnceLock<std::time::Instant> = std::sync::OnceLock::new();
unsafe extern "C" fn timed_entry(arguments: *const u64, output: *mut u64) -> u64 {
    EXECUTION_START.set(std::time::Instant::now()).unwrap();
    // SAFETY: the wrapper forwards the compiler-owned ABI unchanged.
    unsafe { mech_control_entry(arguments, output) }
}
fn main(){''',1)
   text=text.replace('run_cli(mech_control_entry,','run_cli(timed_entry,',1)
   at=text.rfind('}')
   text=text[:at]+'''    std::io::Write::flush(&mut std::io::stdout()).unwrap();
    let elapsed = EXECUTION_START.get().expect("native entry ran").elapsed().as_secs_f64();
    eprintln!("MECH_AOT_EXECUTION_SECONDS {elapsed:.9}");
'''+text[at:]
   boundary='compiled entry invocation through host output flush; descriptor and argument preparation excluded'
  else:
   text=text.replace('    if let Err(error) = unsafe { context.run(mech_sequence_entry) }','    let execution_start = std::time::Instant::now();\n    if let Err(error) = unsafe { context.run(mech_sequence_entry) }',1)
   at=text.rfind('}')
   text=text[:at]+'''    let elapsed = execution_start.elapsed().as_secs_f64();
    eprintln!("MECH_AOT_EXECUTION_SECONDS {elapsed:.9}");
'''+text[at:]
   boundary='compiled entry invocation through Context completion and stdout flush; constant decoding, host and pool construction excluded'
  for name in ['constants.json','control.json']:
   if(source/name).exists():shutil.copy2(source/name,dest/name)
  path=dest/'src/probe.rs';path.write_text(text)
  link=list(p['link']);link[link.index(str(source/'src/main.rs'))]=str(path);link[-1]=str(dest/'app')
 subprocess.run(link,cwd=build,check=True)
 objpath=next(Path(x.split('link-arg=',1)[1])for x in link if x.startswith('link-arg=')and x.endswith('.o'))if not(source/'main.c').is_file()else source/'main.o'
 assert sha(objpath)==p['object_sha256']
 programs[b]=dict(link=link,binary_sha256=sha(dest/'app'),source_sha256=p['source_sha256'],object_sha256=p['object_sha256'],host_source_sha256=sha(path),measurement_boundary=boundary)
 print(b,flush=True)
atom(out/'probes.json',dict(schema='compiled-aot-execution-probes.v1',compiler_revision=base['compiler_revision'],unmodified_build_sha256=sha(build/'build.json'),timing='child monotonic clock, after host preparation through final output; not process launch or interpreter execution',programs=programs))
