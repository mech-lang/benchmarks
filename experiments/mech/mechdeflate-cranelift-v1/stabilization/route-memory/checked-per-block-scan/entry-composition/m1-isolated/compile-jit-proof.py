from pathlib import Path
import shlex
import subprocess
import os
import sys
root=Path(sys.argv[1])
trial=root/'checked-per-block-scan-trial'
stage=root/'two-level-package'
target=root/'release-test-target'/'release'
deps=target/'deps'
common=['rustc','+nightly-2026-03-03','--edition','2024','-C','strip=debuginfo','-L',f'dependency={deps}','-L',f'dependency={stage}']
for path in (target/'build').glob('*/out'):
    common += ['-L',f'native={path}']
libs={
    'mech_compute':'9cd63599a438101f','grapheme':'2e22bda36eb1f0f8',
    'cranelift_jit':'340f0aa394437878','sha2':'145c13694bd4f53a',
    'serde_json':'d4cbf430bef4d513','cranelift_frontend':'84b881f601780d19',
    'toml_edit':'c54979860784fca0','serde':'5cbf1b42347c2038',
    'mech_core':'3f09556dc3716cd3','cranelift_native':'3636c325c21d71e0',
    'miniz_oxide':'de9ad10a1ce6fd65','hashbrown':'d20f4ad24099052b',
    'cranelift_object':'592a1926f157b343','wide':'24e8d1268668e37f',
    'cranelift_codegen':'a0872db98de4377b','mech_engine':'aab75a1b7100ce56',
    'cranelift_module':'aad00047d380e1a5','mech_syntax':'235f3926eeaaf33c',
}
def lib(name):
    if name in libs: return deps/f'lib{name}-{libs[name]}.rlib'
    return stage/f'lib{name}.rlib'
def bindings(names):
    return [arg for n in names for arg in ('--extern',f'{n}={lib(n)}')]
def run(label,args):
    (stage/f'{label}.command').write_text(shlex.join(args)+'\n')
    with (stage/f'{label}.log').open('w') as log:
        rc=subprocess.run(args,stdout=log,stderr=log,cwd=trial,env=env).returncode
    (stage/f'{label}.exit').write_text(f'{rc}\n')
    if rc:
        print((stage/f'{label}.log').read_text()[-7000:])
        raise SystemExit(rc)
env={k:v for k,v in os.environ.items() if not k.startswith('MECH_')}
env['CARGO_PKG_VERSION']='0.3.5'
env['CARGO_MANIFEST_DIR']=str(trial/'hosts/gpu')
features=[arg for feat in ('aot','jit','canonical-native-runtime','canonical-native','canonical-native-program-runtime','canonical-native-program') for arg in ('--cfg',f'feature="{feat}"')]
if 'test-only' not in sys.argv:
    if 'check' in sys.argv:
        common.extend(['--emit','metadata'])
    run('isolated-jit-library',common+['--crate-type','rlib','--crate-name','mech_gpu','-C','opt-level=1','-C','codegen-units=32']+
        features+bindings([n for n in libs if n!='mech_syntax']+['web_time','libloading'])+
        ['hosts/gpu/src/lib.rs','-o',str(stage/'libmech_gpu.rmeta' if 'check' in sys.argv else lib('mech_gpu'))])
    if 'check' in sys.argv or 'library-only' in sys.argv: raise SystemExit(0)
program=trial/'hosts/gpu/tests/canonical_artifact_program.rs'
test_source=program.read_text()
helpers=test_source[test_source.index('fn artifacts('):test_source.index('fn reference(')]
test=stage/'jit-proof-tests.rs'
test.write_text(f"""
extern crate self as mech_stdlib;
use mech_core::{{ManagedMemoryBudget, Value, ValueDataDraft, snapshot::{{SnapshotValidationContext, ValueDraft}}}};
use mech_engine::{{CanonicalSourceFrontend, ProgramArtifact, SourceDocumentOutputKind}};
use mech_gpu::native_artifact::{{JitProgramArtifact, NativeExecutionLimits, NativeProgramExecutionLimits}};
use mech_syntax::document::{{AstNode, DocumentId, DocumentSyntax, ParseConfig, Revision, TextSnapshot, parse_canonical_document}};
pub fn source_catalog() -> std::sync::Arc<mech_core::FunctionCatalog> {{
    static CATALOG: std::sync::OnceLock<std::sync::Arc<mech_core::FunctionCatalog>> = std::sync::OnceLock::new();
    CATALOG.get_or_init(|| {{
        let mut catalog=mech_core::FunctionCatalogBuilder::new();
        mech_engine::install_intrinsic_native_plan(&mut catalog).unwrap();
        mech_engine::install_intrinsic_resident(&mut catalog).unwrap();
        mech_engine::install_intrinsic_source(&mut catalog).unwrap();
        std::sync::Arc::new(catalog.build().unwrap())
    }}).clone()
}}
{helpers}
#[path = "{trial/'hosts/gpu/tests/support/checked_nested_byte_table.rs'}"]
mod checked_nested_byte_table;
""")
run('isolated-jit-test-build',common+['--test','-O']+
    bindings(['mech_gpu','mech_core','mech_engine','mech_syntax','serde_json'])+
    [str(test),'-o',str(stage/'jit-proof-tests')])
run('isolated-jit-tests',[str(stage/'jit-proof-tests'),'--nocapture','--test-threads=1'])
