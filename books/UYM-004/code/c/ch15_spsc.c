#include <assert.h>
#include <pthread.h>
#include <sched.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdatomic.h>
#include <stdio.h>

enum { N = 4, COUNT = 100000 };
typedef struct {
    _Atomic unsigned head, tail;
    uint32_t slots[N];
} Queue;

static unsigned next(unsigned n) { return (n + 1u) % N; }

/* Exactly one producer and one consumer for each initialized queue. */
static bool push(Queue *q, uint32_t value) {
    unsigned h = atomic_load_explicit(&q->head, memory_order_relaxed);
    unsigned n = next(h);
    if (n == atomic_load_explicit(&q->tail, memory_order_acquire))
        return false;
    q->slots[h] = value;
    atomic_store_explicit(&q->head, n, memory_order_release);
    return true;
}

static bool pop(Queue *q, uint32_t *value) {
    unsigned t = atomic_load_explicit(&q->tail, memory_order_relaxed);
    if (t == atomic_load_explicit(&q->head, memory_order_acquire))
        return false;
    *value = q->slots[t];
    atomic_store_explicit(&q->tail, next(t), memory_order_release);
    return true;
}

static void *producer(void *arg) {
    Queue *q = arg;
    for (uint32_t i = 0; i < COUNT; ++i)
        while (!push(q, i)) sched_yield();
    return NULL;
}

static void *consumer(void *arg) {
    Queue *q = arg;
    for (uint32_t i = 0; i < COUNT; ++i) {
        uint32_t v;
        while (!pop(q, &v)) sched_yield();
        assert(v == i);
    }
    return NULL;
}

int main(void) {
    Queue q = {0};
    uint32_t v = 0;
    assert(!pop(&q, &v));
    for (uint32_t i = 0; i < N - 1u; ++i) assert(push(&q, i));
    assert(!push(&q, 99));
    assert(pop(&q, &v) && v == 0);
    assert(push(&q, 3));
    for (uint32_t i = 1; i <= 3; ++i) assert(pop(&q, &v) && v == i);
    assert(!pop(&q, &v));
    pthread_t a, b;
    assert(pthread_create(&a, NULL, producer, &q) == 0);
    assert(pthread_create(&b, NULL, consumer, &q) == 0);
    assert(pthread_join(a, NULL) == 0);
    assert(pthread_join(b, NULL) == 0);
    assert(!pop(&q, &v));
    puts("ch15 C SPSC PASS: boundaries + 100000 ordered words");
}
