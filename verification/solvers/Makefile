CC ?= gcc
CFLAGS ?= -O2 -std=c11 -Wall -Wextra

.PHONY: all clean

all: ulam_clique ulam_clique_bounded

ulam_clique: ulam_clique.c
	$(CC) $(CFLAGS) -o $@ $<

ulam_clique_bounded: ulam_clique_bounded.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f ulam_clique ulam_clique_bounded
