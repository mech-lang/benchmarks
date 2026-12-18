set -euo pipefail
cd "$JOB";umask 077;ulimit -c 0
export PYTHONPATH="$RC"
test "$(grep -c ' ok$' variants/safety-tree.log)" = 4
grep -q '^415 cases 0 mismatches' variants/safety-tree.log
mkdir tree-pair
for arm in before after;do
 file=dev-unchanged/build/program.o
 if [ "$arm" = after ];then file=safety-tree/tree.o;fi
 path=$(cd "$(dirname "$file")" && pwd)/$(basename "$file")
 cc -O2 -std=c11 -Werror -Wall -Wextra -Idev-unchanged/include -Ipilot panel/matched.c pilot/encoder.o pilot/libdeflate-alloc.o pilot/libdeflate-arm.o "$path" dev-unchanged/levels/6/program.o dev-unchanged/lib/libmechdeflate.a -liconv -lresolv -lz -pthread -Wl,-map,"tree-pair/$arm.map" -o "tree-pair/$arm"
 grep -Fq "$path" "tree-pair/$arm.map"
 test "$(nm -gU "tree-pair/$arm"|grep -Ec ' _mech_compact_mechdeflate(_l6)?_v2$')" = 2
 shasum -a 256 "tree-pair/$arm" "$file" dev-unchanged/levels/6/program.o dev-unchanged/lib/libmechdeflate.a panel/matched.c pilot/{encoder,libdeflate-alloc,libdeflate-arm}.o > "tree-pair/$arm.sha"
done
bash reserve-abba.sh tree-pair tree-runs
