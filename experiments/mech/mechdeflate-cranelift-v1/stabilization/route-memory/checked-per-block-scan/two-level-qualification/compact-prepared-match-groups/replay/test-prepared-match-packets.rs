mod native_artifact {
    pub mod compact_runtime {
        #[repr(C)]
        pub struct NativeStatus { pub status: u64, pub origin: u64 }
        pub type View = [u64; 6];
        mod sliding_history {
            const CHUNK: usize = 16_384;
            const ROW: usize = 98_304;
            #[path = "/Users/coreymontella/.codex/worktrees/mechdeflate-library-verification/mech/hosts/gpu/src/native_artifact/compact_runtime/sliding_match_groups.rs"]
            mod groups;
        }
    }
}
