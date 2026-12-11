
from pathlib import Path
import shlex
import subprocess
import sys

top = Path(__file__).parent
s = top / "native-source-plan"
s.mkdir()
saved = top / "scoped-history-probe"
template = (top / "history-private-query-both" / "query.rs").read_text()
native = template[template.index("fn main() {"):template.index("    let config = cli::command::compiler")]
native = native.replace("let [_, config, source, _limits, output, form]", "let [_, source, output]")
text = template[:template.index("use mech_gpu::native_artifact")] + (
    "use mech_runtime::{FileSourceResolver, ModuleBuildOptions, RuntimeBuilder, SourceRequest};\n"
    + native
    + """    let plan = mech_engine::native_artifact::lower_native_program_artifact_with_definition_table_limit(
        product.artifact(), &catalog, 536_870_912,
    ).unwrap();
    assert!(plan.validate_current_visits().is_ok());
    fs::write(output, serde_json::to_vec(&plan).unwrap()).unwrap();
}
""")
code = s / "plan.rs"
code.write_text(text)
args = shlex.split((saved / "frontier.command").read_text())
args[-3] = str(code)
args[-1] = str(s / "plan")
with (s / "build.log").open("wb") as f:
    r = subprocess.run(args, stdout=f, stderr=subprocess.STDOUT)
if r.returncode:
    print((s / "build.log").read_text()[-3000:])
    sys.exit(r.returncode)
p = s / "plan.json"
subprocess.run([str(s / "plan"), sys.argv[1], str(p)], check=True)
print(p, p.stat().st_size)
