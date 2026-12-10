
#![allow(dead_code)]
use std::{path::{Path, PathBuf}, fs, sync::Arc};
use mech_core::{FunctionCatalog, FunctionCatalogBuilder, GenericError, MechError, MResult};
use mech_engine::ProgramArtifact;
use mech_runtime::{CanonicalCompilationSources, InMemorySourceResolver, ModuleBuildOptions, RuntimeBuilder, SourceRequest};
use serde_json::{Value as Json, json};

fn build_error<T>(reason: impl Into<String>) -> MResult<T> {
    Err(MechError::new(GenericError { msg: reason.into() }, None))
}
fn native_error(error: serde_json::Error) -> MechError {
    MechError::new(GenericError { msg: error.to_string() }, None)
}
#[derive(Clone)]
struct BuildOptions {
    paths: Vec<String>,
    compiler_config: Option<PathBuf>,
    native_compile_limits: Option<PathBuf>,
    mechdeflate_level6: Option<[String;3]>,
}
enum PreparedBuildOrigin {
    CanonicalSource { _artifact: ProgramArtifact, _sources: CanonicalCompilationSources },
    SourceUnpairedBytecode,
}
struct PreparedBuildInput { origin: PreparedBuildOrigin }
struct CliOutcome;
impl CliOutcome { fn success() -> Self { Self } }
fn source_catalog() -> Arc<FunctionCatalog> {
    let mut builder = FunctionCatalogBuilder::new();
    mech_engine::install_intrinsic_native_plan(&mut builder).unwrap();
    mech_engine::install_intrinsic_resident(&mut builder).unwrap();
    mech_engine::install_intrinsic_source(&mut builder).unwrap();
    Arc::new(builder.build().unwrap())
}
fn prepare_build_input(options: &BuildOptions, _name: &str, _count: usize, _native: bool) -> MResult<(PreparedBuildInput, ())> {
    let path = &options.paths[0];
    let mut resolver = InMemorySourceResolver::new();
    resolver.insert_canonical_string("main.mec", &fs::read_to_string(path)?)?;
    let mut compiler = RuntimeBuilder::new().function_catalog(source_catalog()).source_resolver(resolver).build_compiler()?;
    let compilation = compiler.compile_canonical_roots_retained(&[SourceRequest::new("main.mec")],
        ModuleBuildOptions::new("0.3.5", "v0.3", "native", &[], &[]))?;
    let (product,sources) = compilation.into_parts();
    Ok((PreparedBuildInput { origin: PreparedBuildOrigin::CanonicalSource {
        _artifact: product.artifact().clone(), _sources: sources
    } }, ()))
}
mod cranelift {
    use super::*;
    use mech_gpu::native_artifact::NativeCompileLimits;
    pub(super) const RETAINED_SOURCE_PAIRING: &str = "retained-canonical-compilation";
pub(super) const UNPAIRED_BYTECODE: &str = "source-unpaired-bytecode";

pub(super) fn revision(artifact: &ProgramArtifact) -> String {
    artifact
        .revision()
        .as_bytes()
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect()
}
fn source_record(source: &mech_runtime::CanonicalCompilationSource) -> Json {
    let document = source.document();
    json!({
        "canonical_uri": source.canonical_uri(),
        "document_revision": document.source().revision().0,
        "nominal_origin_canonical_bytes": document.nominal_origin().map(|origin| origin.canonical_bytes()),
        "nominal_package_id": document.nominal_package_id(),
        "source_utf8_bytes": document.source().to_contiguous_string().into_bytes(),
    })
}
pub(super) fn provenance(
    artifact: &ProgramArtifact,
    sources: Option<&mech_runtime::CanonicalCompilationSources>,
) -> MResult<Vec<u8>> {
    let (pairing, roots, dependencies) = match sources {
        Some(sources) => (
            RETAINED_SOURCE_PAIRING,
            sources
                .roots()
                .iter()
                .map(source_record)
                .collect::<Vec<_>>(),
            sources
                .dependencies()
                .iter()
                .map(source_record)
                .collect::<Vec<_>>(),
        ),
        None => (UNPAIRED_BYTECODE, Vec::new(), Vec::new()),
    };
    serde_json::to_vec_pretty(&json!({
        "schema": "mech.canonical-native-build-provenance.v1",
        "provenance_only": true,
        "source_pairing": pairing,
        "program_revision": revision(artifact),
        "roots": roots,
        "dependencies": dependencies,
    }))
    .map_err(native_error)
}
pub(super) fn compile_limits(path: Option<&Path>) -> MResult<NativeCompileLimits> {
    match path {
        None => Ok(NativeCompileLimits::default()),
        Some(path) => parse_compile_limits(&fs::read(path)?),
    }
}
pub(super) fn parse_compile_limits(bytes: &[u8]) -> MResult<NativeCompileLimits> {
    serde_json::from_slice(bytes).map_err(native_error)
}

}
mod compact {
    use super::*;
    use super::cranelift::{provenance, RETAINED_SOURCE_PAIRING};
    #[path = "/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/src/cli/commands/build_compact/config.rs"]
    mod config;
    use config::SavedConfig;
    #[path = "/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/src/cli/commands/build_compact/package.rs"]
    mod package;
    #[path = "/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/src/cli/commands/build_compact/library.rs"]
    mod library;
    struct Emission {
        object: Vec<u8>,
        descriptor: Json,
        report: Json,
        provenance: Vec<u8>,
        input_kind: &'static str,
        source_pairing: &'static str,
        program_revision: String,
    }
    pub fn run(options: BuildOptions, output: &Path) -> MResult<CliOutcome> {
        package::preflight(output)?;
        let saved = SavedConfig::load(options.compiler_config.as_ref().unwrap())?;
        let (prepared, _) = prepare_build_input(&options, "mechdeflate", 0, true)?;
        library::build(&options, &prepared, &saved, output)
    }
}
fn main() {
    let args = std::env::args().skip(1).collect::<Vec<_>>();
    let [primary, config, limits, secondary, config6, limits6, output] = args.as_slice() else {
        panic!("primary config limits secondary config limits output")
    };
    let options = BuildOptions {
        paths: vec![primary.clone()],
        compiler_config: Some(config.into()),
        native_compile_limits: Some(limits.into()),
        mechdeflate_level6: Some([secondary.clone(), config6.clone(), limits6.clone()]),
    };
    if let Err(error) = compact::run(options, Path::new(output)) {
        eprintln!("{error:?}");
        std::process::exit(1);
    }
}
