
from pathlib import Path
import shlex,subprocess,sys

scratch=Path(__file__).parent
previous=scratch/'prepared-existing-query'
trial=Path(sys.argv[1])
trial.mkdir()
source=(previous/'query-probe.rs').read_text().replace(
    'NativeCompileLimits, NativeCompilationReport, emit_checked_compact_object,',
    'NativeCompilationReport, emit_compact_closed_object_with_configuration_for_diagnostic,',
).replace(
    '    let module = source.file_stem().unwrap().to_str().unwrap();\n','',
).replace(
    '    let limits: NativeCompileLimits = serde_json::from_slice(&fs::read(limits).unwrap()).unwrap();\n','',
).replace(
    '        artifact, &catalog, &config, limits, module, Some(&mut report),',
    '        artifact, &catalog, &config, false, Some(&mut report),',
).replace(
    'let selected = emit_checked_compact_object(',
    'let selected = emit_compact_closed_object_with_configuration_for_diagnostic(',
).replace(
    '        Ok(object) => fs::write(dir.join("diagnostic.o"), object.object_bytes()).unwrap(),',
    '        Ok((object, metadata)) => {\n            fs::write(dir.join("diagnostic.o"), object).unwrap();\n            fs::write(dir.join("metadata.json"), serde_json::to_vec_pretty(&metadata).unwrap()).unwrap();\n        }',
).replace(
    'let [_, config, source, limits, output, form]', 'let [_, config, source, _limits, output, form]',
)
(trial/'query.rs').write_text(source)
config_file=Path('cli/command/config.rs')
(trial/config_file).parent.mkdir(parents=True)
(trial/config_file).write_bytes((previous/config_file).read_bytes())
args=shlex.split((scratch/'scoped-history-probe/frontier.command').read_text())
args[-3]=str(trial/'query.rs')
args[-1]=str(trial/'query-compiler')
with (trial/'build.log').open('wb') as log:
    subprocess.run(args,stderr=log,stdout=log,check=True)
args=shlex.split((previous/'query.command').read_text())
args[0]=str(trial/'query-compiler')
args[-2]=str(trial)
if len(sys.argv) == 3:
    args[2] = sys.argv[2]
(trial/'compile.command').write_text(shlex.join(args)+'\n')
with (trial/'run.log').open('wb') as log:
    p=subprocess.run(args,stderr=log,stdout=log)
print('private query diagnostic',p.returncode)
print('\n'.join((trial/'run.log').read_text().splitlines()[-8:]))
sys.exit(p.returncode)
