def newline (c:u8) = c == 10 || c == 13
def line_start (input:[]u8) (i:i64) = i == 0 || newline input[i-1]
def markers (input:[]u8):[]i64 =
  let block = 1048576
  in loop offsets = ([] :> [0]i64) for part < (length input+block-1)/block do
    let start = part*block
    let stop = i64.min (start+block) (length input)
    let found = filter (\i -> (input[i] == 62 || input[i] == 59) && line_start input i) (start..<stop)
    in offsets ++ found

def header_end (input:[]u8) (start:i64):i64 =
  let end = loop i = start while i < length input && !newline input[i] do i+1
  in if end == length input then end
     else if input[end] == 13 && end+1 < length input && input[end+1] == 10 then end+2
     else end+1

def sequence (input:[]u8) (marks:[]i64) (first:i64) (last:i64):[]u8 =
  let pieces = loop bytes = "" for i in first..<last do
    let start = header_end input marks[i]
    let stop = marks[i+1]
    let letters = filter (\c -> !newline c) input[start:stop]
    in bytes ++ letters
  in pieces

entry main (_n:i64) (input:[]u8):[]u8 =
  let from = "ACGTUMRWSYKVHDBNacgtumrwsykvhdbn"
  let to = "TGCAAKYWSRMBDHVNTGCAAKYWSRMBDHVN"
  let lut = scatter (replicate 256 0u8) (map i64.u8 from) to
  let marks = markers input ++ [length input]
  let headers = filter (\i -> input[marks[i]] == 62) (iota (length marks-1))
  let boundaries = headers ++ [length marks-1]
  in loop text = "" for r < length headers do
    let start = marks[headers[r]]
    let stop = header_end input start
    let header = input[start:stop]
    let header = if stop > start && newline input[stop-1] then
                   take (length header-(if length header > 1 && input[stop-2] == 13 && input[stop-1] == 10 then 2 else 1)) header
                 else header
    let dna = sequence input marks headers[r] boundaries[r+1]
    let n = length dna
    let complement = map (\c -> lut[i64.u8 c]) dna
    let checked = assert (all (!=0) complement) complement
    let bytes = map (\i ->
      let j = i/61*60+i%61
      in if i%61 == 60 || j >= n then 10u8 else checked[n-1-j]) (iota (n+(n+59)/60))
    in text ++ header ++ "\n" ++ bytes
