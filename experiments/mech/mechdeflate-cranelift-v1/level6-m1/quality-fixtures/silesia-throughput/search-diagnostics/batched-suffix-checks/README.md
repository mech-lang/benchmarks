# Batched suffix comparisons

The two- and four-candidate walks load a packed predecessor record and
check the suffixes for its eligible positions together. They check the
prefixes in the original order and return the remaining depth at the
first full hit.

Both built with the qualified Cranelift compiler and reproduced all 81
incumbent fixture streams, including the seven smaller than libdeflate.
They independently inflated all 12 Silesia inputs and matched the
libdeflate output byte for byte.

On the five-file screen, the pair took 2.753068 s
against 1.916575 s for Mech and
1.266167 s for libdeflate. It took
2.1743× libdeflate's time and
1.4365× the paired Mech time.

The four-candidate forward traversal took 2.722667 s
against 1.963116 s for Mech and 1.288143 s
for libdeflate. It took 2.1136× libdeflate's time and
38.69% longer than Mech. Scratch storage filled when the
harness wrote the reverse webster record. The archive preserves every
forward block, the complete pair comparison, the saved reverse x-ray
blocks, and the medians printed for reverse webster.

[Summary and console medians](summary.json) · [Raw timing blocks and verification](observations.json.gz)
· [Native build inputs](sources.tar.gz) · [Builder](build.py)
