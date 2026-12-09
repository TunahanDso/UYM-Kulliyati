use std::sync::atomic::{AtomicU32, AtomicUsize, Ordering};

const N: usize = 4;
struct Queue {
    head: AtomicUsize,
    tail: AtomicUsize,
    slots: [AtomicU32; N],
}
struct Producer<'a>(&'a Queue);
struct Consumer<'a>(&'a Queue);

impl Queue {
    fn new() -> Self {
        Self {
            head: AtomicUsize::new(0),
            tail: AtomicUsize::new(0),
            slots: std::array::from_fn(|_| AtomicU32::new(0)),
        }
    }
    fn split(&mut self) -> (Producer<'_>, Consumer<'_>) {
        (Producer(self), Consumer(self))
    }
}
impl Producer<'_> {
    fn push(&mut self, value: u32) -> bool {
        let q = self.0;
        let h = q.head.load(Ordering::Relaxed);
        let n = (h + 1) % N;
        if n == q.tail.load(Ordering::Acquire) {
            return false;
        }
        q.slots[h].store(value, Ordering::Relaxed);
        q.head.store(n, Ordering::Release);
        true
    }
}
impl Consumer<'_> {
    fn pop(&mut self) -> Option<u32> {
        let q = self.0;
        let t = q.tail.load(Ordering::Relaxed);
        if t == q.head.load(Ordering::Acquire) {
            return None;
        }
        let v = q.slots[t].load(Ordering::Relaxed);
        q.tail.store((t + 1) % N, Ordering::Release);
        Some(v)
    }
}

#[test]
fn boundary_and_wrap() {
    let mut q = Queue::new();
    let (mut p, mut c) = q.split();
    assert_eq!(c.pop(), None);
    for i in 0..3 {
        assert!(p.push(i));
    }
    assert!(!p.push(99));
    assert_eq!(c.pop(), Some(0));
    assert!(p.push(3));
    for i in 1..=3 {
        assert_eq!(c.pop(), Some(i));
    }
    assert_eq!(c.pop(), None);
}
#[test]
fn concurrent_fifo() {
    let mut q = Queue::new();
    let (mut p, mut c) = q.split();
    std::thread::scope(|s| {
        s.spawn(move || {
            for i in 0..100_000 {
                while !p.push(i) {
                    std::thread::yield_now();
                }
            }
        });
        s.spawn(move || {
            for i in 0..100_000 {
                loop {
                    if let Some(v) = c.pop() {
                        assert_eq!(v, i);
                        break;
                    }
                    std::thread::yield_now();
                }
            }
            assert_eq!(c.pop(), None);
        });
    });
}
