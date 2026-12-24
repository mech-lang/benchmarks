unsafe extern "C" { fn mech_control_entry(arguments:*const u64,output:*mut u64)->u64; }
static EXECUTION_START: std::sync::OnceLock<std::time::Instant> = std::sync::OnceLock::new();
unsafe extern "C" fn timed_entry(arguments: *const u64, output: *mut u64) -> u64 {
    EXECUTION_START.set(std::time::Instant::now()).unwrap();
    // SAFETY: the wrapper forwards the compiler-owned ABI unchanged.
    unsafe { mech_control_entry(arguments, output) }
}
fn main(){
    // SAFETY: this application links the object and descriptor emitted together
    // by the admitted native control compiler; the ABI is library-owned.
    if let Err(error)=unsafe{mech_gpu::control::run_cli(timed_entry,include_str!("../control.json"))}{eprintln!("{error}");std::process::exit(1);}
    std::io::Write::flush(&mut std::io::stdout()).unwrap();
    let elapsed = EXECUTION_START.get().expect("native entry ran").elapsed().as_secs_f64();
    eprintln!("MECH_AOT_EXECUTION_SECONDS {elapsed:.9}");
}
