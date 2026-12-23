"""Blank-last completion of compatible top orders.

For each column, last(i,j) gives the most recent row at or before i
with a defined entry in j, or -1 if no such row exists.  The promise is
that no forced preference for a later column is ever reversed.  See
paper/journal/scope.tex.  These routines do not test that promise.
"""


def completed_key(last, key):
    """Extend strict defined keys without accessing a blank.

    Preserve the global comparison of defined cells if the supplied keys
    are globally strict.  Extra components distinguish all blank positions.
    """
    def entry(i, j):
        t = last(i, j)
        if type(t) is not int or not -1 <= t <= i:
            raise ValueError("last occurrence")
        if t == i:
            return 0, key(i, j)
        if t == -1:
            return 1, i, 1, j
        return 1, i, 0, -t, key(t, j)
    return entry


def column_runs(m, runs):
    """Build last(i,j) and the row capacities from column availability.

    runs[j] lists disjoint half-open row intervals [a,b) in increasing order.
    Returns a query function, an m-entry vector and the total number of
    defined cells.  If each list has bounded length this takes O(m+n) time
    and space with constant-time queries.  Empty rows and columns are legal.
    """
    if type(m) is not int or m < 0:
        raise ValueError("height")
    diffs = [0]*(m+1)
    intervals = []
    total = 0
    for col in runs:
        stop = 0
        out = []
        for a, b in col:
            if (type(a) is not int or type(b) is not int
                    or not stop <= a < b <= m):
                raise ValueError("column interval")
            out.append((a, b))
            diffs[a] += 1
            diffs[b] -= 1
            total += b-a
            stop = b
        intervals.append(out)
    for i in range(1, m):
        diffs[i] += diffs[i-1]
    diffs.pop()

    def last(i, j):
        for a, b in reversed(intervals[j]):
            if i >= a:
                return min(i, b-1)
        return -1

    return last, diffs, total
