import "../stdlib/common"
def newline (c:u8) = c == 10 || c == 13
def lines (input:[]u8) =
  filter (\i -> (i == 0 || newline input[i-1]) && !newline input[i]) (iota (length input))
entry main (_n:i64) (input:[]u8):[]u8 =
  let from = "ACGTUMRWSYKVHDBNacgtumrwsykvhdbn"
  let to = "TGCAAKYWSRMBDHVNTGCAAKYWSRMBDHVN"
  let lut = scatter (replicate 256 0u8) (map i64.u8 from) to
  let starts = filter (\i -> input[i] == 62 || input[i] == 59) (lines input)
  let ends = drop (i64.min 1 (length starts)) starts ++ [length input]
  let (out,dna,_) = loop (out,dna,active) = ("","",false) for i < length starts do
    let start = starts[i]
    let stop = loop j = start while j < length input && !newline input[j] do j+1
    let line = input[start:stop]
    in if line[0] == 62 then
         let raw = filter (\c -> !newline c) input[stop:ends[i]]
         let comp = map (\c -> lut[i64.u8 c]) raw
         in (out ++ wrap 60 (reverse dna) ++ line ++ "\n", assert (all (!=0) comp) comp, true)
       else if !active then (out,dna,active)
       else let end = loop j = stop while j < ends[i] && newline input[j] do j+1
            let raw = filter (\c -> !newline c) input[end:ends[i]]
            let comp = map (\c -> lut[i64.u8 c]) raw
            in (out, dna ++ (assert (all (!=0) comp) comp), active)
  in out ++ wrap 60 (reverse dna)
