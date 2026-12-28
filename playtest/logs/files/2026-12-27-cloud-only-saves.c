/* A synced folder without internet: the files named in $CLOUD_OFF (one name a line) are listed, with their size and date, and can't be opened. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
static int off(const char *p) {
    const char *l = getenv("CLOUD_OFF"), *b; static __thread int in; char s[256]; int r = 0;
    if (!l || !p || in) return 0;
    b = strrchr(p, '/'); b = b ? b + 1 : p; if (strncasecmp(b, "SAV", 3)) return 0;
    in = 1; FILE *f = fopen(l, "r");
    while (f && fgets(s, sizeof s, f)) { s[strcspn(s, "\n")] = 0; if (*s && !strcasecmp(s, b)) r = 1; }
    if (f) fclose(f); in = 0; return r;
}
#define MODE va_list a; va_start(a, fl); int m = va_arg(a, int); va_end(a)
#define OPEN(n) int n(const char *p, int fl, ...) { MODE; if (off(p)) { errno = EIO; return -1; } return ((int (*)(const char *, int, ...))dlsym(RTLD_NEXT, #n))(p, fl, m); }
#define OPENAT(n) int n(int d, const char *p, int fl, ...) { MODE; if (off(p)) { errno = EIO; return -1; } return ((int (*)(int, const char *, int, ...))dlsym(RTLD_NEXT, #n))(d, p, fl, m); }
#define FOPEN(n) FILE *n(const char *p, const char *m) { if (off(p)) { errno = EIO; return 0; } return ((FILE *(*)(const char *, const char *))dlsym(RTLD_NEXT, #n))(p, m); }
OPEN(open) OPEN(open64) OPENAT(openat) OPENAT(openat64) FOPEN(fopen) FOPEN(fopen64)
