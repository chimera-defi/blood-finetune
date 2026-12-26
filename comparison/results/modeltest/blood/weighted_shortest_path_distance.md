```blood
@derive(Copy)
priv struct QueueItem {
    cost: u64,
    vertex: u64,
}

priv fn queue_swap(mut heap: Vec<QueueItem>, i: u64, j: u64) {
    let first = QueueItem { cost: heap[i].cost, vertex: heap[i].vertex }
    let second = QueueItem { cost: heap[j].cost, vertex: heap[j].vertex }
    heap[i] = second
    heap[j] = first
}

priv fn queue_push(mut heap: Vec<QueueItem>, cost: u64, vertex: u64) {
    let i: u64 = heap.len()
    heap.push(QueueItem { cost: cost, vertex: vertex })
    while i > 0 {
        let parent: u64 = (i - 1) / 2
        if heap[parent].cost <= heap[i].cost {
            break
        }
        queue_swap(mut heap, parent, i)
        i = parent
    }
}

priv fn queue_remove_top(mut heap: Vec<QueueItem>) {
    queue_swap(mut heap, 0, heap.len() - 1)
    let _ = heap.pop() ?? QueueItem { cost: 0, vertex: 0 }
    let i: u64 = 0
    while i < heap.len() {
        let left: u64 = 2 * i + 1
        let right: u64 = left + 1
        let smallest: u64 = i
        if left < heap.len() {
            if heap[left].cost < heap[smallest].cost {
                smallest = left
            }
        }
        if right < heap.len() {
            if heap[right].cost < heap[smallest].cost {
                smallest = right
            }
        }
        if smallest == i {
            break
        }
        queue_swap(mut heap, i, smallest)
        i = smallest
    }
}

pub fn weighted_shortest_path_distance(n: u64, adj: Vec<Vec<u64>>, weights: Vec<Vec<u64>>, source: u64, target: u64) -> Option<u64> {
    if source >= n || target >= n {
        return .None
    }
    let best: Map<u64, u64> = Map.new()
    let heap: Vec<QueueItem> = []
    best.insert(source, 0)
    queue_push(mut heap, 0, source)
    while heap.len() > 0 {
        let cost: u64 = heap[0].cost
        let u: u64 = heap[0].vertex
        queue_remove_top(mut heap)
        if u == target {
            return .Some(cost)
        }
        if cost <= (best.lookup(u) ?? cost) && u < adj.len() && u < weights.len() {
            let adj_len: u64 = adj[u].len()
            let weight_len: u64 = weights[u].len()
            let count: u64 = if adj_len < weight_len { adj_len } else { weight_len }
            for j in 0..count {
                let next: u64 = adj[u][j]
                let weight: u64 = weights[u][j]
                if next < n && weight <= std.u64.MAX - cost {
                    let candidate: u64 = cost + weight
                    let improves: bool = match best.lookup(next) {
                        .Some(old) => candidate < old,
                        .None => true,
                    }
                    if improves {
                        best.insert(next, candidate)
                        queue_push(mut heap, candidate, next)
                    }
                }
            }
        }
    }
    .None
}
```