
from pathlib import Path
import os
import shlex
import shutil
import subprocess
import sys
import time

base = Path(__file__).parent
stage = base / "native-source-query"
stage.mkdir()
snapshot = stage / "gpu"
shutil.copytree("hosts/gpu/src", snapshot / "src")
relative = "src/native_artifact/program/compact"
emit = snapshot / relative / "emit.rs"
parallel = snapshot / relative / "parallel.rs"

def replace(path, old, new):
    contents = path.read_text()
    assert contents.count(old) == 1, (path, old, contents.count(old))
    path.write_text(contents.replace(old, new))

replace(parallel, "    pub fn flow(&self, plan: &Plan)", """    // Diagnostic location in the canonical frozen plan. The production
    // boundary must come from the current sliding history proof.
    pub(super) fn source_query(
        plan: &Plan,
        symbol: &str,
        body: usize,
        push: usize,
        inputs: Vec<u32>,
        output: u32,
    ) -> Self {
        let mut sites = std::collections::BTreeSet::new();
        let mut work = vec![body];
        while let Some(site) = work.pop() {
            if site != push && sites.insert(site as u32) {
                work.extend(super::flow::successors(plan.blocks()[site].terminator()));
            }
        }
        assert!(sites.len() < 1200);
        Self {
            symbol: symbol.into(), body, push, output, inputs,
            sites: sites.into_iter().collect(),
        }
    }

    pub fn flow(&self, plan: &Plan)""")
replace(emit, "    let plan = prepared.plan();\n    let layout", """    let plan = prepared.plan();
    let source_queries = compiler_inputs.var_os("MECH_COMPACT_ROUTE_SOURCELOCS").is_some()
        && checked.is_none();
    let layout""")
replace(emit, "    let phases = if countdown {", "    let phases = if countdown || source_queries {")
replace(emit, "    let mut workers = Vec::new();", """    if source_queries {
        let primary = super::parallel::Entry::source_query(
            plan, "mech_probe_primary", 26168, 26166,
            vec![16873, 16874, 16875, 16877, 16879], 16881,
        );
        let lazy = super::parallel::Entry::source_query(
            plan, "mech_probe_lazy", 27082, 27151,
            vec![17431, 17433, 17434, 17438, 17442, 17443], 17477,
        );
        let mut reports = Vec::new();
        for entry in [primary, lazy] {
            reports.push(define_entry(module, prepared, observe, &shared, Some(&entry), &[], false, None)?);
        }
        return Ok(serde_json::json!({"queries": reports}));
    }
    let mut workers = Vec::new();""")
replace(emit, "        || !plan.collections().is_empty();", """        || plan.blocks().iter().enumerate().any(|(site, block)| {
            flow.reachable[site]
                && matches!(block.action(), mech_engine::native_artifact::NativeIterationAction::CollectionBegin { .. })
        });""")
replace(emit, "                    if worker.is_some() || is_helper || terminal_appends.is_some() {",
    "                    if (worker.is_some() && !route_locations) || is_helper || terminal_appends.is_some() {")
previous = base / "scoped-history-probe"
command = shlex.split((previous / "gpu.command").read_text())
original = Path(command[-3])
assert original.name == "lib.rs"
command[-3] = str(snapshot / "src/lib.rs")
command[-1] = str(stage / "libmech_gpu.rlib")
env = {**os.environ,
       "CARGO_PKG_VERSION":"0.3.5",
       "CARGO_MANIFEST_DIR":str(Path.cwd() / "hosts/gpu"),
       "MECH_INLINE_OWNER_RECORDS":"12"}

def run(name,args):
    (stage / (name + ".command")).write_text(shlex.join(args) + "\n")
    clock = time.monotonic()
    log = stage / (name + ".log")
    with log.open("wb") as f:
        result = subprocess.run(args, stdout=f, stderr=subprocess.STDOUT, env=env)
    print(name, result.returncode, round(time.monotonic()-clock, 3), flush=True)
    if result.returncode:
        print(log.read_text()[-2200:])
        sys.exit(result.returncode)

run("gpu", command)
cli = stage / "cli/command"
cli.mkdir(parents=True)
query = base / "history-private-query-both"
source = stage / "query.rs"
source.write_bytes((query / "query.rs").read_bytes())
config = (query / "cli/command/config.rs").read_text()
anchor = "let compiler = NativeCompilerConfiguration::capture("
assert config.count(anchor) == 1
config = config.replace(anchor, '''let mut legacy = legacy;
        legacy.insert("MECH_COMPACT_ROUTE_SOURCELOCS".to_owned(), "1".to_owned());
        ''' + anchor)
(cli / "config.rs").write_text(config)
args = shlex.split((previous / "frontier.command").read_text())
args = [f"mech_gpu={stage}/libmech_gpu.rlib" if a.startswith("mech_gpu=") else a for a in args]
args[-3] = str(source)
args[-1] = str(stage / "compiler")
run("frontier", args)
args = shlex.split((previous / "level6.command").read_text())
args[0] = str(stage / "compiler")
args[-2] = str(stage)
run("source", args)
