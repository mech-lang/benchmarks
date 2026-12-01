"""Write the signed operands and Python reference output for the GMP binding check."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]/'tools/qualification'))
from roc_v01_bigint_probe import encode, fixtures


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('expected',type=Path)
    args=parser.parse_args()
    operands=fixtures()+[(-10,3,1),(10,-3,2),(-10,-3,0),(0,-1,2**64-1)]
    args.input.write_text(''.join(f'{encode(a)}|{encode(b)}|{factor}\n' for a,b,factor in operands))
    args.expected.write_text(''.join(f'{a//b}|{a*factor}|{a+b}|{a-b}|{a*b}\n' for a,b,factor in operands))


if __name__=='__main__':
    main()
