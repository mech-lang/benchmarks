import "../stdlib/common"
import "../lib/github.com/diku-dk/containers/map/hashmap"
import "../lib/github.com/diku-dk/containers/core/key"
module table = mk_linear_hashmap u64key
type~ counts = ?[n].table.map [n] i64

def newline (c:u8) = c == 10 || c == 13
def marker (input:[]u8) (i:i64) =
  let name = ">THREE"
  in i+6 <= length input && all (\j -> input[i+j] == name[j]) (iota 6) &&
    (i+6 == length input || newline input[i+6] || input[i+6] == 32 || input[i+6] == 9)

def read_dna (input:[]u8):[]u8 =
  let first = loop i = 0i64 while i < length input && !((i == 0 || newline input[i-1]) && marker input i) do i+1
  let start = loop i = first while i < length input && !newline input[i] do i+1
  let end = loop i = start while i < length input && !(input[i] == 62 && newline input[i-1]) do i+1
  let raw = input[start:end]
  let (_,dna,n) = loop (comment,bytes,k) = (false,replicate (length raw) 0u8,0i64) for i < length raw do
    let c = raw[i]
    let comment = if newline c then false else comment || (c == 59 && (i == 0 || newline raw[i-1]))
    in if comment || newline c then (comment,bytes,k)
       else let code = if upper c == 65 then 0u8 else if upper c == 67 then 1 else if upper c == 71 then 2 else 3
            in (comment, bytes with [k] = code, k+1)
  in take n dna

def encode (text:[]u8):u64 =
  loop key = 0u64 for c in text do
    key*4+(if upper c == 65 then 0 else if upper c == 67 then 1 else if upper c == 71 then 2 else 3)

def decode (width:i64) (key:u64):[]u8 =
  let symbols = "ACGT"
  in map (\j -> symbols[i64.u64 ((key >> u64.i64 (2*(width-j-1)))&3)]) (iota width)

#[noinline]
def histogram (dna:[]u8) (width:i64) (first:i64) (last:i64):counts =
  let empty = table.from_array () ([] :> [0](u64,i64))
  -- Grow a small table with the remaining windows in this range.
  in #[sequential] loop t = empty for block < 2 do
    let base = if block == 0 then first else i64.min last (first+16)
    let n = if block == 0 then i64.min 16 (last-base) else last-base
    let mask = (1u64 << u64.i64 (2*width))-1
    let (_,keys) = loop (key,keys) = (0u64,replicate n (0u64,1i64)) for i < n+width-1 do
      let key = ((key << 2) | u64.u8 dna[base+i]) & mask
      in (key, if i+1 < width then keys else keys with [i+1-width] = (key,1i64))
    -- The library looks up each key and adds its count in the table.
    in table.insert_with () (+) 0i64 t keys

def counts_for [n] (dna:[]u8) (width:i64) (keys:[n]u64):[n]i64 =
  let windows = i64.max 0 (length dna-width+1)
  let chunk = 8192
  let parts = (windows+chunk-1)/chunk
  let partials = map (\part ->
    let first = part*chunk
    let last = i64.min windows (first+chunk)
    let t = histogram dna width first last
    in map (\key -> match table.lookup () key t case #some v -> v case #none -> 0i64) keys) (iota parts)
  in reduce (map2 (+)) (replicate n 0i64) partials

def frequency (dna:[]u8) (width:i64):[]u8 =
  let bins = 1i64 << (2*width)
  let values = copy (counts_for dna width (map u64.i64 (iota bins)))
  let total = length dna-width+1
  let (_,text) = loop (values,text) = (values,"") for _i < bins do
    let key = loop best = 0i64 for j < bins do if values[j] > values[best] then j else best
    let value = values[key]
    let text = if value <= 0 then text else
      text ++ decode width (u64.i64 key) ++ " " ++ fixed 3 (100*f64.i64 value/f64.i64 total) ++ "\n"
    in (values with [key] = -1,text)
  in text ++ "\n"

entry main (_n:i64) (input:[]u8):[]u8 =
  let dna = read_dna input
  let text = frequency dna 1 ++ frequency dna 2
  in loop text = text for i < 5 do
    let queries = ["GGT               ","GGTA              ","GGTATT            ","GGTATTTTAATT      ","GGTATTTTAATTTATAGT"]
    let widths = [3i64,4,6,12,18]
    let query = take widths[i] queries[i]
    let hits = (counts_for dna (length query) [encode query])[0]
    in text ++ decimal hits ++ "\t" ++ query ++ "\n"
