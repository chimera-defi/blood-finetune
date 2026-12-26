```clever
fun run_length_decode_text(encoded: &String): String? {
  val src = encoded.utf8.share()
  val len = src.len
  val limit = 1000000u64
  var out = Bytes()
  var total = 0u64
  var i = 0u64
  while (i < len) decreases (len - i) {
    val start = i
    val lead = src[i]
    val width = if (lead < 128u8) 1u64 else if (lead < 224u8) 2u64 else if (lead < 240u8) 3u64 else 4u64
    i = i + width
    if (i >= len) { return null }
    if (src[i] < 49u8 || src[i] > 57u8) { return null }
    var count = 0u64
    while (i < len && src[i] >= 48u8 && src[i] <= 57u8) decreases (len - i) {
      count = count * 10u64 + (src[i] - 48u8).toU64()
      if (count > limit) { return null }
      i = i + 1u64
    }
    if (count > limit - total) { return null }
    total = total + count
    for (r in 0u64 until count) {
      for (k in 0u64 until width) {
        out.push(src[start + k])
      }
    }
  }
  String.fromUtf8(out)
}
```