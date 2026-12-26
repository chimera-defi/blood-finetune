#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

int main(int argc, char **argv) {
    if (argc < 2) return 1;
    long n = atol(argv[1]);
    if (n < 2) {
        printf("0 0\n");
        return 0;
    }
    unsigned char *sieve = malloc((size_t)n);
    if (!sieve) return 1;
    memset(sieve, 1, (size_t)n);
    sieve[0] = sieve[1] = 0;
    for (long i = 2; i * i < n; i++) {
        if (sieve[i]) {
            for (long j = i * i; j < n; j += i) sieve[j] = 0;
        }
    }
    long count = 0;
    int64_t total = 0;
    for (long i = 2; i < n; i++) {
        if (sieve[i]) {
            count++;
            total += i;
        }
    }
    printf("%ld %lld\n", count, (long long)total);
    free(sieve);
    return 0;
}
