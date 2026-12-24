# Provenance of the latitude example

The numerical sample is derived from Natural Earth, 1:50m Cultural
Vectors, Populated Places Simple, version 5.1.2, retrieved 24 December
2026. The [product page](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-populated-places/)
also links to a version with more attribute columns. The [terms](https://www.naturalearthdata.com/about/terms-of-use/)
state that the raster and vector map data are in the public domain.
Credit for the data goes to Natural Earth and its contributors. The
project license covers the program. It does not restrict use of the
underlying public-domain data.

The input for the optional provenance check is the
[original Simple ZIP](https://naturalearth.s3.amazonaws.com/50m_cultural/ne_50m_populated_places_simple.zip).
The reference ZIP is 133631 bytes with SHA-256
`a6ebb4be4672de4cd2b94b04cdc9a1bd5a5cb684d28c0e75f535152e5f07a296`.
This URL may change content if the data provider releases an update.
The extractor refuses a different archive.

The file latitudes.txt retains the Y coordinate from every point in
ne_50m_populated_places_simple.shp. No name, longitude, population
weight or other field is used. Multiply each binary64 value by one
million, round with Python round, sort the resulting integers and write
one per line with a final LF. There are 1251 rows, 1242 distinct values.
SHA-256 after LF normalization is
`d316a10e8089b6fc9a88c55b101e1098ea6d50b734452290768854390e277382`.

~~~sh
python -B -S extract_latitudes.py ne_50m_populated_places_simple.zip --verify
python -B -S check_latitudes.py --full
~~~

Only the first command needs the original ZIP. The second command uses
the included integers. Without --full it uses every seventeenth observation,
starting at index zero. The positions printed by Python use zero-based
row and column numbers.

The column coordinates are the sorted point latitudes. Apply one of
three transforms to the row coordinates alone. Use centers of 30-degree
bands, centers of one-degree bands, or the unchanged values. Bands have
their origin at zero and include the lower endpoint. A key is the
absolute coordinate difference followed by row number and column number.
The midpoint rank in the full test is 782501. The independent reference
sorts the integer encoding ((difference * m + row) * n + column) of all
keys. No city networking, routing, or population claim follows from a
one-dimensional example.

The input generator is allowed to see the coordinates. Neither search
receives those arrays. Each method gets a fresh key function cache.
The build probes are included in the index total. The subsequent check
of a correct and an incorrect proposal is excluded from those totals.
The times printed on the last line for each variant include Python
overhead. They are intended for reproducing the run on the same host.
