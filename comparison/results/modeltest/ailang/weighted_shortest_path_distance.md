```ailang
module sol

import std/list (foldl, zip)
import std/array as A
import std/map as M
import std/option (Option, Some, None)

type Heap = HNil | HNode(int, int, int, Heap, Heap)

pure func rank(h: Heap) -> int =
  match h {
    HNil => 0,
    HNode(r, _, _, _, _) => r
  }

pure func build(k: int, v: int, a: Heap, b: Heap) -> Heap =
  if rank(a) >= rank(b)
  then HNode(rank(b) + 1, k, v, a, b)
  else HNode(rank(a) + 1, k, v, b, a)

pure func merge(a: Heap, b: Heap) -> Heap =
  match a {
    HNil => b,
    HNode(_, ka, va, la, ra) => match b {
      HNil => a,
      HNode(_, kb, vb, lb, rb) =>
        if ka <= kb
        then build(ka, va, la, merge(ra, b))
        else build(kb, vb, lb, merge(a, rb))
    }
  }

pure func flip(x: int) -> int = x ^ 0x8000000000000000

pure func addSat(d: int, w: int) -> int {
  let s = d + w
  if flip(s) < flip(d) then 0 - 1 else s
}

pure func relax(n: int, d: int, acc: (M.Map[int, int], Heap), edge: (int, int)) -> (M.Map[int, int], Heap) {
  let (dist, heap) = acc
  let (v, w) = edge
  if v < 0 || v >= n then acc
  else {
    let key = flip(addSat(d, w))
    let better = match M.lookup(dist, v) {
      Some(old) => key < old,
      None => true
    }
    if better
    then (M.insert(dist, v, key), merge(heap, HNode(1, key, v, HNil, HNil)))
    else acc
  }
}

pure func search(n: int, adj: A.Array[[int]], weights: A.Array[[int]], target: int, dist: M.Map[int, int], heap: Heap) -> Option[int] =
  match heap {
    HNil => None,
    HNode(_, key, u, left, right) => {
      let rest = merge(left, right)
      let stale = match M.lookup(dist, u) {
        Some(best) => key > best,
        None => false
      }
      if stale then search(n, adj, weights, target, dist, rest)
      else if u == target then Some(flip(key))
      else {
        let ns = match A.getOpt(adj, u) {
          Some(xs) => xs,
          None => []
        }
        let ws = match A.getOpt(weights, u) {
          Some(xs) => xs,
          None => []
        }
        let d = flip(key)
        let next = foldl(\acc e. relax(n, d, acc, e), (dist, rest), zip(ns, ws))
        let (dist2, heap2) = next
        search(n, adj, weights, target, dist2, heap2)
      }
    }
  }

export func weighted_shortest_path_distance(n: int, adj: [[int]], weights: [[int]], source: int, target: int) -> Option[int] {
  if source < 0 || source >= n || target < 0 || target >= n then None
  else {
    let start = flip(0)
    let dist = M.insert(M.empty(), source, start)
    search(n, A.fromList(adj), A.fromList(weights), target, dist, HNode(1, start, source, HNil, HNil))
  }
}
```