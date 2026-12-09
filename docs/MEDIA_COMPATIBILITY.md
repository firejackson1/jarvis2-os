# Media compatibility

For Jarvis2 OS 1.1.0 Beta 1 (OTA19), the following formats still need end-to-end playback tests.

| Format | Evidence | What needs confirmation on OTA19 |
| --- | --- | --- |
| Dolby Vision | The earlier f38 engineering build loaded the Dolby Vision module. Its OEM module and firmware matched stock build 15640252. [Hardware record](KERNEL_SOURCE_PROVENANCE.md) | Play a known Dolby Vision clip and verify Dolby Vision on the TV’s signal display. Record the clip’s Dolby Vision profile. |
| HDR10 and HDR10+ | No OTA19 display-mode test is recorded. | Test each format on a compatible TV and record the HDR mode it reports. |
| HEVC Main 10 and AV1 | No OTA19 hardware-decoding test is recorded. | Play a sample of each and record the decoder selected, resolution, and frame rate. |
| Dolby Digital, Dolby Digital Plus, DD+ Atmos, and DTS | The settings code reads the formats advertised by the HDMI audio sink. [HDMI capability parser](../apps/RemoteSettings/src/app/jarvis2/remote/HdmiCaps.java) | Play a matching audio track and check the receiver’s input-format display. |
| TrueHD/Atmos, DTS-HD, and DTS:X | Experimental lossless passthrough work is documented for an earlier preview. [Known issues](KNOWN_ISSUES.md) | Verify each bitstream on a compatible receiver, including the Atmos or DTS:X indication where applicable. |

For video tests, connect Jarvis2 directly to the TV. For audio passthrough tests, connect it directly to the receiver and enable passthrough in the player. Record the build, player, sample format, and reported output so results can be reproduced.
