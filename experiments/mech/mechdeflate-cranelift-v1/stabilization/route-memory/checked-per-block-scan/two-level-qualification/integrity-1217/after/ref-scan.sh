set -eu
umask 077
cd "$JOB"
export PYTHONPATH="$RC"
p=parser-libraries/reference
for arm in before after; do
 obj=dev-unchanged/levels/6/program.o
 if [ "$arm" = after ];then obj="$p/program.o";fi
 test "$(nm -gU "$obj" |grep -c ' _mech_compact_mechdeflate_l6_v2$')" = 1
 cc -O2 -std=c11 -Werror -Wall -Wextra -Idev-unchanged/include -Ipilot panel/matched.c pilot/encoder.o pilot/libdeflate-alloc.o pilot/libdeflate-arm.o dev-unchanged/build/program.o "$obj" dev-unchanged/lib/libmechdeflate.a -liconv -lresolv -lz -pthread -Wl,-map,"$p/$arm.map" -o "$p/$arm"
 test "$(grep -c 'program.o$' "$p/$arm.map")" = 2
 shasum -a 256 "$p/$arm" "$obj" dev-unchanged/build/program.o dev-unchanged/lib/libmechdeflate.a "$p/$arm.map" panel/matched.c >"$p/$arm.sha"
done
