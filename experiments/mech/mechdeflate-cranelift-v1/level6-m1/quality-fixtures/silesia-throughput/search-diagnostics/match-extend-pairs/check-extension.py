"""Check every mismatch position and every tail length."""

from itertools import product


def checked_pair(left, right, maximum, eager):
    length=4
    while length+16<=maximum:
        first=int.from_bytes(left[length:length+8],'little') ^ int.from_bytes(right[length:length+8],'little')
        second=(int.from_bytes(left[length+8:length+16],'little') ^ int.from_bytes(right[length+8:length+16],'little')
                if eager or first==0 else 0)
        if first or second:
            word=first or second
            return length+(0 if first else 8)+((word & -word).bit_length()-1)//8
        length+=16
    return next((i for i in range(length,maximum) if left[i]!=right[i]), maximum)


def main():
    left=bytes(range(256))+b'\xff\x00'
    for mismatch, extent in product(range(4,259),range(5,259)):
        right=bytearray(left)
        if mismatch<258:
            right[mismatch]^=255
        assert checked_pair(left,right,extent,False)==checked_pair(left,right,extent,True)==min(extent,mismatch)
    print('64,770 mismatch and extent pairs agree in both orders')


if __name__=='__main__':
    main()
