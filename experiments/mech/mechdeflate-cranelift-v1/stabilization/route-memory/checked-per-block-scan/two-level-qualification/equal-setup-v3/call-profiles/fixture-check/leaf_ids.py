"""Check the exact ID allocator and debit with the measured runtime dependencies."""
from pathlib import Path
import subprocess
import sys
import tempfile

work, runtime, dependencies, transitive = map(Path, sys.argv[1:])
source = (work / "mod.rs").read_text()
source = source[:source.index("#[derive(Debug)]\npub struct NativeWorkMeter")]
tests = (work / "tests.rs").read_text()
tests = tests[tests.index("#[test]\n#[cfg(feature = \"canonical-native-program-runtime\")]\nfn reserved_ids_exhaust"):]
scope = r"""
#[test]
fn full_debit_or_refusal_without_lending_a_root_to_an_active_scope() {
    let mut ids = LeafIds::default();
    assert!(ids.prepay(37, 37).is_some());
    assert!(ids.prepay(37, 38).is_none());
    assert!(ids.prepay(37, u64::MAX).is_none());
    let memory = ManagedMemoryBudget::new(8192);
    let parent = NativeLibraryWorkBudget::new(100, 20, &memory).unwrap();
    let before = ids.0.clone();
    parent.with_scope(|| {
        assert!(ids.prepay(37, 0).is_none());
        let mut other = LeafIds::default();
        std::thread::scope(|scope| {
            scope.spawn(|| assert!(other.prepay(37, 37).is_some()));
        });
    }).unwrap();
    assert_eq!(before, ids.0);
    assert_eq!(parent.used(), (0, 0));
    assert!(ids.prepay(37, 37).is_some());
    let ordinary = RootDebit::new(11, 10).unwrap();
    assert_eq!((ordinary.limit, ordinary.used), (11, 10));
    assert!(!ids.0.contains(&ordinary.identity));
}

#[test]
fn only_claimed_ids_can_be_used_after_the_global_counter_is_full() {
    let source = AtomicU64::new(u64::MAX - 3);
    let mut ids = LeafIds::default();
    for expected in u64::MAX - 3..u64::MAX {
        let paid = RootDebit::issue(11, 11, || ids.take(&source)).unwrap();
        assert_eq!((paid.identity, paid.used, paid.limit), (expected, 11, 11));
    }
    assert!(RootDebit::issue(11, 0, || ids.take(&source)).is_err());
}
"""
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "lib.rs"
    output = path.with_name("leaf")
    path.write_text("mod native_artifact {\n"
                    "pub use mech_gpu::native_artifact::{NativeExecutionError, NativeExecutionPhase};\n"
                    "mod work {\n" + source + tests + scope + "\n}\n}\n")
    args = ["rustc", "+nightly-2026-03-03", "--edition=2024", "--test", "-O",
            "-C", "debug-assertions=yes", "-C", "overflow-checks=yes",
            "--cfg", 'feature="canonical-native-program-runtime"',
            "-Ldependency=" + str(dependencies), "-Ldependency=" + str(transitive),
            "--extern", "mech_gpu=" + str(runtime)]
    for crate in ("mech_core", "mech_engine"):
        lib, = dependencies.glob("lib" + crate + "-*.rlib")
        args.extend(["--extern", crate + "=" + str(lib)])
    subprocess.run([*args, str(path), "-o", str(output)], check=True)
    subprocess.run([output], check=True)
