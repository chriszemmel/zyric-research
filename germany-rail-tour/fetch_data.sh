#!/bin/sh
# Download the inputs. The timetable files at these URLs change daily ("latest", next 30 days);
# the results were computed from the files with the SHA-256 sums below (fetched 2026-11-27 20:29 UTC).
# Raw data is not stored in this repository.
set -e
mkdir -p data && cd data
curl -fsSL -o rv.zip https://download.gtfs.de/germany/rv_free/latest.zip
curl -fsSL -o fv.zip https://download.gtfs.de/germany/fv_free/latest.zip
curl -fsSL -o vg250.zip https://daten.gdz.bkg.bund.de/produkte/vg/vg250_ebenen_0101/aktuell/vg250_01-01.utm32s.gpkg.ebenen.zip
cat > expected.sha256 <<'SUMS'
246f9224417c3f7ddba15329162b3a954325b805c9d5c4b7830c60d1e9ccee26  rv.zip
0fe1458a7a63c4167c708add97e53fe03d1b94c059f268e4969d6dca3200d85d  fv.zip
6b096eb4862b4eafda9294e425fb5a6d0e7773eb5815a4d4edc78b639ec2728f  vg250.zip
SUMS
sha256sum -c expected.sha256 || echo "Checksums differ: these are newer files than the ones used for the published results."
unzip -oq rv.zip -d rv && unzip -oq fv.zip -d fv && unzip -oq vg250.zip -d vg250
