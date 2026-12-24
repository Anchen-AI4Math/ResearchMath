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
python -B -S check_band_tables.py --full
~~~

Only the first command needs the original ZIP. The search procedure
receives an entry function for (absolute difference, column), not
the arrays of coordinates. Each row uses its latitude, or the center
of the one-degree or thirty-degree band containing that latitude.
The task is to find the column at rank 626 in each of 1251 rows.
Each result is checked by sorting the row. A direct one-dimensional
method exploiting the coordinates is outside the comparison here.
