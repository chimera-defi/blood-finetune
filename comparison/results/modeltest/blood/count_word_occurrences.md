```blood
pub fn count_word_occurrences(text: str, word: str) -> u64 {
    let wanted: Vec<u32> = []
    for c in word.chars() {
        wanted.push(lower_code_point(c))
    }
    let count: u64 = 0
    let pos: u64 = 0
    let same: bool = true
    for c in text.chars() {
        if is_space_code_point(c) {
            if same && pos > 0 && pos == wanted.len() {
                count += 1
            }
            pos = 0
            same = true
        } else {
            if pos >= wanted.len() {
                same = false
            } else if wanted[pos] != lower_code_point(c) {
                same = false
            }
            pos += 1
        }
    }
    if same && pos > 0 && pos == wanted.len() {
        count += 1
    }
    count
}

priv fn is_space_code_point(c: u32) -> bool {
    if c == 32 || (c >= 9 && c <= 13) {
        true
    } else if c == 133 || c == 160 || c == 5760 {
        true
    } else if c >= 8192 && c <= 8202 {
        true
    } else {
        c == 8232 || c == 8233 || c == 8239 || c == 8287 || c == 12288
    }
}

// Covers ASCII, Latin-1, basic Greek and basic Cyrillic.
priv fn lower_code_point(c: u32) -> u32 {
    if c >= 65 && c <= 90 {
        c + 32
    } else if c >= 192 && c <= 222 && c != 215 {
        c + 32
    } else if c >= 913 && c <= 939 && c != 930 {
        c + 32
    } else if c >= 1040 && c <= 1071 {
        c + 32
    } else if c >= 1024 && c <= 1039 {
        c + 80
    } else {
        c
    }
}
```