from pathlib import Path
import sys
path=Path(sys.argv[1])/'src/native_artifact/compact_runtime'
def patch(filename,before,after):
 p=path/filename
 s=p.read_text()
 assert s.count(before)==1,before
 p.write_text(s.replace(before,after))
patch("mod.rs","        self.counters.payload_requests += 1;",'''        eprintln!("alloc {} {capacity} {stride} {bytes} {alignment} {zeroed} {mapped}", unsafe { (*owner).slot });
        self.counters.payload_requests += 1;''')
patch("mod.rs","        let slot = record.slot;\n        let data = record.data;\n        #[cfg(feature = \"canonical-native-program-runtime\")]",'''        let slot = record.slot;
        eprintln!("free {slot} {bytes}");
        let data = record.data;
        #[cfg(feature = "canonical-native-program-runtime")]''')
patch("fixed_transform.rs","        let cache = NonNull::new(unsafe { alloc_zeroed(Layout::new::<Self>()) })?;",'''        eprintln!("transform {}", size_of::<Self>());
        let cache = NonNull::new(unsafe { alloc_zeroed(Layout::new::<Self>()) })?;''')
patch("fixed_transform.rs","        self.entries.iter_mut().find_map(|entry| {",'''        eprintln!("sort {words}");
        self.entries.iter_mut().find_map(|entry| {''')
patch("fixed_transform.rs","    let entry = {",'''    eprintln!("phase {length}");
    let entry = {''')
patch("fixed_transform.rs","                return PhaseResult { status: 0, site: 0 };",'''                eprintln!("replay {length}");
                return PhaseResult { status: 0, site: 0 };''')
