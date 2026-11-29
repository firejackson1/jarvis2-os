# GKI source companion for Android build 14657224

This archive contains the ten source projects and the observed kernel
configuration for Google's android14-5.15-2026-01_r1 ARM64 GKI build.
The included manifest identifies all 20 source and toolchain revisions.

Use the included CI manifest to obtain a complete build checkout from the
pinned upstream projects. This archive supplies the source snapshots,
including the core kernel, build scripts, and project licenses. Obtain the
ten toolchain and auxiliary prebuilt projects from the pinned manifest.
Use a Git checkout for Kleaf release stamping.

The stock and certified GKI compressed payload SHA-256 is
d9ef1096d33fe9f431f4d0cb54f5604a57f5f2fd41b2b86e7c9d499b1571dbae.
The matching embedded and locally generated configuration SHA-256 is
01f6290d3728b6a034c0cca7102cab710ef4c3f324fe087d2cb108fad496d902.

From the complete workspace, the pinned Kleaf release target is
`//common:kernel_aarch64_dist`. The observed source commit timestamp is
1767477160. Component licenses and notices apply to their respective sources.
This archive covers the generic kernel and its build sources. Jarvis2 vendor
modules, device trees, vendor firmware and prebuilt boot images are separate.
