# quota-rotation

Convert integer workstation quotas into a compact, conflict-free shift schedule. Standard-library Python 3.10+, MIT.

```python
from quota_rotation import rotation

runs = rotation([
    {"blue": 3, "red": 1},   # worker 0
    {"red": 3, "green": 1},  # worker 1
], slots=4)
print(runs)
# [(3, ('blue', 'red')), (1, ('red', 'green'))]
```

The first run lasts three slots. Worker 0 takes blue and worker 1 takes red. In the last slot they take red and green. No station ever has two workers.

## Contract

Provide an iterable of mappings from hashable station names to nonnegative integer durations. Every worker needs exactly `slots` units of work. Every station has capacity `slots` total. The function rejects overload and inconsistent totals; it does not round, rescale, or relax them. It returns a list of positive integer durations paired with tuples in input-worker order. To represent downtime, add a private idle station for each worker.

There are no dependencies and no expansion into individual time slots. The output meets the quotas, but does not optimize fairness of spacing or the number of context switches.

## How it works

Fill idle capacity using temporary workers, so every row and column has the same remaining total. For any subset of workers, its total demand fits inside the total capacity of its adjacent stations, so an assignment exists by Hall's theorem. Find it by iterative alternating paths. Run it until a quota reaches zero. Every iteration preserves equal totals, removes a positive entry, and never creates one. Finally discard the temporary workers. With E positive quotas and S active stations, padding adds at most 2S entries and at most E + 2S runs are needed when workers are present.

## Check

```sh
python3 -B -m unittest -v
```

Tests include all 225 pairs of three-station four-slot quota vectors, 300 seeded random schedule reconstructions, and a duration above 10^100 slots.
