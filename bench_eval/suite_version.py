"""Pinned WebPageBench suite version.

Bump ``BENCH_VERSION`` when task conditions, logged events, or EMS matching
change. Keep the same string in ``tests/bench/config.json``
(``test_data.bench_version``) and ``liderboard/bench_config.json``
(``benchmark.version``).

1.0.0 — public 152-task suite before this field existed.
1.1.0 — guest counters encode a child and a second room; the grocery product
modal logs basket add/remove; typed rail stations log ``select_city``; the
hotel search form stays in the accessibility tree; EMS scores the last hotel
city and the last rail station per field, and a ``basket_add`` only while that
line is still in the cart.
"""

BENCH_VERSION = "1.1.0"
