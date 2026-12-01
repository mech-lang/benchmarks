# Bounded byte iteration on Apple M1

The six bounded-iteration tests passed at compiler commit `0d7e073508b09d1e27a9c58489ad8af2a7f2141a`. Source and decoded bytecode emitted identical native objects. Each linked runtime-only host ran the unchanged stored writer, the seven-byte framing control and its zero-header variant. The largest stream inflated to all 1,769,446 input bytes. The failed second-block allocation preserved the prior output and the same meter and account succeeded after pressure was released. [Native execution log](checks/iteration.log)

The eight genuine parent witnesses were rebuilt at `8e1ab45266de55b5aff869bc40133595cba55d39`. Their object and bytecode hashes match the pinned receipts in each artifact form. [Parent verification](checks/parent-hash-verification.log)

The candidate runtime linked and executed both sets of original parent objects. The candidate compiler then re-emitted all eight witnesses from each artifact form. Each object and its bound v1 contract matched its original. The signed, unsigned and read-only paths retained zero allocation attempts. [Compatibility log](checks/v1.log)

The remaining focused checks and encoder census are in progress. [Artifacts](artifacts)
