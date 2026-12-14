/* Copyright (c) 2026 Nenad Mićić
 * SPDX-License-Identifier: Apache-2.0
 *
 * Optional second check after verify_snapshot.py. Read the verified March 19
 * CSV on standard input. Check every term and the first composite after each
 * chain. GMP's probable-prime test does not provide a primality certificate.
 */
#include <gmp.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    char line[256];
    if (!fgets(line, sizeof line, stdin)) {
        fputs("Missing CSV header\n", stderr);
        return 1;
    }
    line[strcspn(line, "\r\n")] = '\0';
    if (strcmp(line, "cc,root_hex,digits,bits") != 0) {
        fputs("Unexpected CSV header\n", stderr);
        return 1;
    }

    mpz_t p;
    mpz_init(p);
    unsigned long rows = 0, terms = 0;
    int status = 1;
    while (fgets(line, sizeof line, stdin)) {
        unsigned length, digits, bits;
        int end = 0;
        char root[48];
        line[strcspn(line, "\r\n")] = '\0';
        if (sscanf(line, "%2u,0x%47[0-9A-F],%2u,%3u%n",
                   &length, root, &digits, &bits, &end) != 4 || line[end] ||
            digits < 19 || digits > 47 || bits < 64 || bits > 153 ||
            length < 10 || length > 18 || mpz_set_str(p, root, 16) != 0) {
            fprintf(stderr, "Invalid chain on row %lu\n", rows + 1);
            goto done;
        }
        for (unsigned j = 0; j < length; ++j) {
            if (mpz_probab_prime_p(p, 25) == 0) {
                fprintf(stderr, "0x%s has a composite term at position %u\n", root, j + 1);
                goto done;
            }
            mpz_mul_2exp(p, p, 1);
            mpz_add_ui(p, p, 1);
            ++terms;
        }
        if (mpz_probab_prime_p(p, 25) != 0) {
            fprintf(stderr, "0x%s appears longer than CC%u\n", root, length);
            goto done;
        }
        ++rows;
    }
    if (ferror(stdin) || rows == 0) {
        fputs("Unreadable or empty CSV\n", stderr);
        goto done;
    }
    printf("GMP %s: %lu rows, %lu probable-prime terms, %lu composite next terms\n",
           gmp_version, rows, terms, rows);
    status = 0;
done:
    mpz_clear(p);
    return status;
}
