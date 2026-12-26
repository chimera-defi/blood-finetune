#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    char *word;
    uint64_t count;
} Entry;

typedef struct {
    Entry *slots;
    size_t cap;
    size_t used;
} Table;

static uint64_t hash_str(const char *s) {
    uint64_t h = 1469598103934665603ULL;
    for (; *s; s++) {
        h ^= (unsigned char)*s;
        h *= 1099511628211ULL;
    }
    return h;
}

static void table_init(Table *t, size_t cap) {
    t->slots = calloc(cap, sizeof(Entry));
    if (!t->slots) exit(1);
    t->cap = cap;
    t->used = 0;
}

static void table_grow(Table *t) {
    Table nt;
    table_init(&nt, t->cap * 2);
    for (size_t i = 0; i < t->cap; i++) {
        if (t->slots[i].word) {
            uint64_t h = hash_str(t->slots[i].word) & (nt.cap - 1);
            while (nt.slots[h].word) h = (h + 1) & (nt.cap - 1);
            nt.slots[h] = t->slots[i];
            nt.used++;
        }
    }
    free(t->slots);
    *t = nt;
}

static void table_add(Table *t, const char *word) {
    if ((t->used + 1) * 10 >= t->cap * 7) table_grow(t);
    uint64_t h = hash_str(word) & (t->cap - 1);
    while (t->slots[h].word) {
        if (strcmp(t->slots[h].word, word) == 0) {
            t->slots[h].count++;
            return;
        }
        h = (h + 1) & (t->cap - 1);
    }
    t->slots[h].word = strdup(word);
    if (!t->slots[h].word) exit(1);
    t->slots[h].count = 1;
    t->used++;
}

static int cmp_entry(const void *a, const void *b) {
    const Entry *x = a, *y = b;
    if (x->count != y->count) return x->count < y->count ? 1 : -1;
    return strcmp(x->word, y->word);
}

int main(int argc, char **argv) {
    if (argc < 2) return 1;
    FILE *fh = fopen(argv[1], "rb");
    if (!fh) return 1;
    Table t;
    table_init(&t, 1024);
    char *word = NULL;
    size_t wlen = 0, wcap = 0;
    unsigned char buf[1 << 16];
    size_t nread;
    while ((nread = fread(buf, 1, sizeof buf, fh)) > 0) {
        for (size_t i = 0; i < nread; i++) {
            unsigned char c = buf[i];
            if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')) {
                if (c >= 'A' && c <= 'Z') c = (unsigned char)(c - 'A' + 'a');
                if (wlen + 1 >= wcap) {
                    wcap = wcap ? wcap * 2 : 64;
                    word = realloc(word, wcap);
                    if (!word) exit(1);
                }
                word[wlen++] = (char)c;
            } else if (wlen) {
                word[wlen] = '\0';
                table_add(&t, word);
                wlen = 0;
            }
        }
    }
    if (wlen) {
        word[wlen] = '\0';
        table_add(&t, word);
    }
    fclose(fh);
    free(word);
    Entry *arr = NULL;
    if (t.used) {
        arr = malloc(t.used * sizeof(Entry));
        if (!arr) exit(1);
    }
    size_t n = 0;
    for (size_t i = 0; i < t.cap; i++) {
        if (t.slots[i].word) arr[n++] = t.slots[i];
    }
    if (n > 1) qsort(arr, n, sizeof(Entry), cmp_entry);
    size_t top = n < 20 ? n : 20;
    for (size_t i = 0; i < top; i++) {
        printf("%s %llu\n", arr[i].word, (unsigned long long)arr[i].count);
    }
    return 0;
}
