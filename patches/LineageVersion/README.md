# LineageOS build date

Apply this series to the pinned `vendor/lineage` revision
`85fbbf9a6601ca7af759aa0aa06d32f7a9800b36`. Set
`LINEAGE_BUILD_DATE` before configuring the product. The explicit UTC day
sets the LineageOS version labels and the LineageOS AAPT version-code input.
An explicit `YYYYMMDD_HHMMSS` value retains the time in the version labels
and supplies only the day to AAPT. Without a pin, the original wall-clock
defaults apply.

Use the recorded release date for a repeat build. The archived `148a63d`
producing build used `20261128` in its LineageOS labels and the
`1795601128` source epoch in its Android build properties.
[Historical reproduction](../../docs/CURRENT_REPRODUCTION.md#match-the-producing-lineageos-version-date)
