# Two-level standard compiler replay

The standard CLI emitted both individual packages and the two-level package from the frozen inputs. Both program objects are members of one archive. [Verification](verification.json) records SHA-256 values for the full admission inventory, selected resources and serialized work at each level. These records agree between each individual package and the two-level package. The verifier also rejected a changed archive byte, altered work policy and a mismatched lexical range identity.

This directory preserves the replay stage. The separate direct invocation of the two-level builder supplies the archive for relocation and public qualification.

The exploratory Huffman tree driver still refuses a reachable cycle without a visit bound. Its input, diagnostic inventory and nonzero status are retained. The two frozen encoders both establish their complete visit bounds.
