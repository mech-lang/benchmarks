-- Reverse complement over buffered records and the complete IUPAC alphabet.
-- Locally authored in OpenAI Codex. Exact model identifier unavailable.
local from = "ACGTUMRWSYKVHDBNacgtumrwsykvhdbn"
local to = "TGCAAKYWSRMBDHVNTGCAAKYWSRMBDHVN"
local complement = {}
for i=1,#from do
    complement[from:sub(i,i)] = to:sub(i,i)
end
local function emit(header, lines)
    if not header then return end
    io.write(header, "\n")
    local bases = table.concat(lines):reverse():gsub(".", function(char)
        return complement[char] or error("Invalid IUPAC byte: " .. char:byte())
    end)
    for offset=1,#bases,60 do
        io.write(bases:sub(offset,offset+59), "\n")
    end
end
local header
local lines = {}
local raw = io.read("*a")
for line in raw:gmatch("[^\r\n]+") do
    local first = line:sub(1,1)
    if first == ">" then
        emit(header, lines)
        header, lines = line, {}
    elseif header and first ~= ";" then
        lines[#lines+1] = line
    end
end
emit(header, lines)
