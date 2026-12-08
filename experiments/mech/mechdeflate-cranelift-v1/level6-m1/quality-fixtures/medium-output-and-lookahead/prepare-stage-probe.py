"""Build diagnostic workers that return a checksum at an encoder boundary."""

from argparse import ArgumentParser
from pathlib import Path
import re


HELPERS = """level6-stage-check-tokens(tokens<[u64]>, at<u64>, count<u64>, value<u64>) => (out<u64>) :=
  more := at < count
  out := (more?
    | true => level6-stage-check-tokens(tokens, at + 1u64, count, bits/wrapping-add(value, huff-get64(tokens, at)))
    | false => value).

level6-stage-check-codes(codes<[u32]>, at<u64>, count<u64>, value<u64>) => (out<u64>) :=
  more := at < count
  out := (more?
    | true => level6-stage-check-codes(codes, at + 1u64, count, bits/wrapping-add(value, bt-word32(huff-get32(codes, at))))
    | false => value).

level6-stage-check-heads(heads<[u16]:1,75856>, at<u64>, value<u64>) => (out<u64>) :=
  more := at < 320u64
  out := (more?
    | true => level6-stage-check-heads(heads, at + 1u64, bits/wrapping-add(value, bt-word16(heads[bits/wrapping-add(75537u64, at)])))
    | false => value).

level6-stage-output(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, signature<u64>) => (out<path-written>) :=
  out := {bytes: sequence/append(bytes, huff-byte(signature)), bitbuf: bitbuf, bitcount: bitcount}.

"""


def replace_body(text,name,body):
    pattern=rf'(^({name}\([^\n]+)\n)(.+?)(?=\n\n)'
    text,found=re.subn(pattern,lambda m:m[1]+body,text,count=1,flags=re.M|re.S)
    assert found==1,name
    return text


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--codebook',action='store_true')
    cli.add_argument('--medium-only',action='store_true')
    args=cli.parse_args()
    s=args.origin.read_text()
    marker='level6-flush-adaptive(bytes<'
    assert s.count(marker)==1
    helpers=HELPERS
    if 'bits/wrapping-add(1u64, bits/and(symbol, 511u64))' in s:
        helpers=helpers.replace('75537u64', '1u64')
    s=s.replace(marker,helpers+marker)
    count='  token-proof := level6-stage-check-tokens(tokens, 0u64, sequence/length(tokens), 0u64)\n'
    if args.codebook:
        long='''  codes := optimal-build-parse-codes(freqs, deflate-table-permutation, deflate-table-reversed, sequence/length(tokens) == 0u64)
  priced := optimal-price-packed-header(codes.precode, codes.tallied.codewords, freqs, deflate-table-precode-extra)
  choice := block-compute-packed-prices(priced, freqs, end - begin, bitcount)
  signature := level6-stage-check-codes(codes.precode.items, 0u64, codes.precode.num-items, bits/wrapping-add(token-proof, choice.dynamic))
'''
        medium='''  priced := level6-medium-build-codes(heads, deflate-table-permutation, sequence/length(tokens) == 0u64)
  code := priced.precode
  header := 14u64 + 3u64 * code.num-explicit-lens
  price := block-price-precode(code.freqs, code.codewords, deflate-table-precode-extra, 0u64, header)
  signature := level6-stage-check-codes(code.items, 0u64, code.num-items, bits/wrapping-add(token-proof, bits/wrapping-add(price, priced.price)))
'''
    else:
        long='  signature := level6-stage-check-codes(freqs, 0u64, 320u64, token-proof)\n'
        medium='  signature := level6-stage-check-heads(heads, 0u64, token-proof)\n'
    if not args.medium_only:
        s=replace_body(s,'level6-flush-adaptive',count+long+'  out := level6-stage-output(bytes, bitbuf, bitcount, signature).')
    s=replace_body(s,'level6-medium-price-flush',count+medium+'  out := level6-stage-output(bytes, 0u64, 0u64, signature).')
    args.destination.write_text(s)


if __name__=='__main__':
    main()
