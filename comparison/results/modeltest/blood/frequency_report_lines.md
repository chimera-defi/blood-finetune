```blood
struct WordTally {
    word: str,
    count: u64,
}

fn flush_word(mut counts: Map<str, u64>, mut buf: std.bytes.Bytes) {
    if !buf.is_empty() {
        let word: str = buf.to_str() ?? ""
        let seen: u64 = counts.lookup(word) ?? 0
        counts.insert(move word, seen + 1)
        buf.clear()
    }
}

pub fn frequency_report_lines(text: str) -> Vec<str> {
    let counts: Map<str, u64> = Map.new()
    let buf = std.bytes.Bytes.new()
    for i in 0..text.len() {
        let b = text.byte(i)
        if b == ' ' || b == '\n' || b == '\t' || b == '\r' || b == 11u8 || b == 12u8 {
            flush_word(mut counts, mut buf)
        } else if b >= 'A' && b <= 'Z' {
            buf.push_byte(b + 32u8)
        } else {
            buf.push_byte(b)
        }
    }
    flush_word(mut counts, mut buf)

    let tallies: Vec<WordTally> = []
    for word in counts.keys_view() {
        let count: u64 = counts.lookup(word) ?? 0
        tallies.push(WordTally { word: word.clone(), count: count })
    }
    tallies.sort_by { (a: WordTally, b: WordTally) -> Ordering =>
        if a.count > b.count {
            .Less
        } else if a.count < b.count {
            .Greater
        } else if a.word < b.word {
            .Less
        } else if a.word > b.word {
            .Greater
        } else {
            .Equal
        }
    }

    let lines: Vec<str> = []
    for tally in tallies {
        lines.push("${tally.word} ${tally.count}")
    }
    lines
}
```