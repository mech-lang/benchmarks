// Appended to the retained JIT harness. All Mech definitions come from the
// current production file. Each test compiles both source and decoded forms.
use mech_core::ValueDataDraft as Data;

fn check_source(source: &str, cases: Vec<(Vec<(&str, Data)>, Data)>) {
    let (forms, last) = artifacts(source);
    for (name, artifact) in ["source", "decoded"].into_iter().zip(forms) {
        let jit = JitProgramArtifact::compile(&artifact, &source_catalog()).unwrap();
        for (i, (fields, expected)) in cases.iter().enumerate() {
            let budget = ManagedMemoryBudget::new(64 * 1024 * 1024);
            let args = inputs(&artifact, fields, &budget);
            let saved = args.clone();
            let mut results = vec![None; artifact.outputs().len()];
            jit.evaluate_into(&args, &mut results, limits(), &budget).unwrap();
            assert!(args.iter().zip(saved.iter()).all(|(a,b)| a.shares_frozen_storage(b)));
            let actual = results[last].as_ref().unwrap().canonical_data_draft().unwrap();
            assert_eq!(actual, *expected, "{name} row {i}");
        }
        println!("{name} {} rows", cases.len());
    }
}

fn row(v: &[u32]) -> Data {
    Data::Matrix(v.iter().copied().map(Data::U32).collect())
}

#[test]
fn production_price_decisions() {
    let mut cases = vec![];
    for mut f in [vec![16u32; 256], vec![3; 256], vec![0; 256]] {
        if f[0] == 0 { f[..4].copy_from_slice(&[3500, 500, 95, 1]); }
        let n: u64 = f.iter().copied().map(u64::from).sum();
        // Integer log identities independent of the leading-zero implementation.
        let price: u64 = f.iter().copied().filter(|&v| v > 0)
            .map(|v| u64::from(v) * u64::from(n.ilog2().saturating_sub(v.next_power_of_two().ilog2())))
            .sum();
        let bound = 6*n + 2*(1u64 << n.ilog2());
        for fixed in [price-1, price, price+1, bound, bound+1] {
            cases.push((vec![("freqs", row(&f)), ("length", Data::U64(n)),
                             ("target", Data::U64(fixed))], Data::Bool(price >= fixed)));
            println!("length {n} lower {price} fixed {fixed} dominated {}", price >= fixed);
        }
    }
    check_source(include_str!("price.mec"), cases);
}

#[test]
fn production_model_stability() {
    let mut cases = vec![];
    let base = vec![9u32;547];
    for n in [4095,4096,4097] {
        for index in [None,Some(0),Some(319),Some(546)] {
            for repeat in [false,true] {
                let mut next = base.clone();
                if let Some(i) = index { next[i] += 1; }
                cases.push((vec![("model", row(&base)), ("next-costs", row(&next)),
                                 ("length", Data::U64(n)), ("can-repeat", Data::Bool(repeat))],
                            Data::Bool(repeat && n >= 4096 && index.is_none())));
            }
        }
    }
    check_source(include_str!("stable.mec"), cases);
}

#[test]
fn production_window_and_storage() {
    let mut cache = vec![];
    let mut nodes = vec![];
    let mut positions = vec![];
    let mut slide = vec![];
    let mut block = vec![];
    for n in [0u64,1,2,513,514,515,516,5838,5839,5840,5999,6000,6001,
              32772,32773,32774,304998,304999,305000,305001] {
        let p = n.min(6000);
        let cap = (1 + (0..p).sum::<u64>()).min(257*p).min(1500513);
        let arg = vec![("n", Data::U64(n))];
        cache.push((arg.clone(), Data::U64(cap)));
        nodes.push((arg.clone(), Data::U64(258+n.min(304999))));
        positions.push((arg, Data::U64(p)));
        slide.push((vec![("remaining",Data::U64(n))], Data::U64(if n <= 32772 {n} else {32768})));
        for begin in [0,32768,65536] {
            block.push((vec![("begin",Data::U64(begin)), ("end",Data::U64(n+begin))],
                        Data::U64(begin + if n <= 304999 {n} else {300000})));
        }
        println!("n {n} positions {p} cache {cap} nodes {}", 258+n.min(304999));
    }
    for (source, cases) in [(include_str!("cache.mec"),cache), (include_str!("nodes.mec"),nodes),
                            (include_str!("positions.mec"),positions), (include_str!("slide.mec"),slide),
                            (include_str!("block.mec"),block)] {
        check_source(source, cases);
    }
}

#[test]
fn production_fixed_price_visit() {
    let mut cases = vec![];
    for length in [9999, 10000, 10001] {
        for seed in [false, true] {
            for done in [false, true] {
                for (lower, actual) in [(0, 0), (0, 1), (32, 31), (32, 32), (32, 33)] {
                    let eligible = length <= 10000 && seed && !done;
                    cases.push((vec![("length", Data::U64(length)), ("seed", Data::Bool(seed)),
                                     ("final-literals", Data::Bool(done)), ("lower", Data::U64(lower)),
                                     ("actual", Data::U64(actual))],
                                Data::Bool(eligible && (lower == 0 || actual >= lower))));
                }
            }
        }
    }
    check_source(include_str!("visit.mec"), cases);
}

#[test]
fn production_first_pass_and_empty_terminal() {
    let mut cases = vec![];
    for length in [9999,10000,10001] {
        for seed in [true,false] {
            for final_literals in [true,false] {
                cases.push((vec![("length", Data::U64(length)),("seed",Data::Bool(seed)),
                                 ("final-literals",Data::Bool(final_literals))],
                            Data::Bool(length < 10001 && seed && !final_literals)));
            }
        }
    }
    check_source(include_str!("first.mec"), cases);
    let mut terminal = vec![];
    for bits in 0..8 {
        for literal in [true, false] {
            let args = vec![("bytes", Data::Matrix(vec![Data::U8(37)].into())),
                            ("bitbuf", Data::U64((1u64<<bits)-1)), ("bitcount", Data::U64(bits)),
                            ("literal-only", Data::Bool(literal))];
            // Encode all three returned fields into one scalar.
            terminal.push((args, Data::U64(37000000 + 100000 + 1000*bits + (1u64<<bits)-1)));
        }
    }
    check_source(include_str!("terminal.mec"), terminal);
}
