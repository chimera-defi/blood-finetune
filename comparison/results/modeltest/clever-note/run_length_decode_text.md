```clever
fun appendRun(dst: &mut Bytes, src: &Bytes, start: U64, width: U64, count: U64) {
  for (k in 0u64 until count) {
    for (j in 0u64 until width) {
      dst.push(src[start + j])
    }
  }
}

fun utf8Width(lead: U8): U64 =
  if (lead < 128u8) 1u64
  else if (lead < 224u8) 2u64
  else if (lead < 240u8) 3u64
  else 4u64

fun run_length_decode_text(encoded: &String): String? {
  val src = encoded.utf8
  var result = Bytes()
  var total = 0u64
  var start = 0u64
  var width = 0u64
  var pending = 0u64
  var count = 0u64
  for (i in 0u64 until src.len) {
    val x = src[i]
    if (pending > 0u64) {
      pending = pending - 1u64
    } else if (width > 0u64 && x >= 48u8 && x <= 57u8) {
      if (count == 0u64 && x == 48u8) { return null }
      count = count * 10u64 + (x - 48u8).toU64()
      if (count > 1000000u64) { return null }
    } else {
      if (width > 0u64) {
        if (count == 0u64) { return null }
        total = total + count
        if (total > 1000000u64) { return null }
        appendRun(result, src, start, width, count)
      }
      start = i
      width = utf8Width(x)
      pending = width - 1u64
      count = 0u64
    }
  }
  if (width > 0u64) {
    if (count == 0u64) { return null }
    total = total + count
    if (total > 1000000u64) { return null }
    appendRun(result, src, start, width, count)
  }
  String.fromUtf8(result)
}
```