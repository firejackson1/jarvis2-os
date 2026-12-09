# Media compatibility in Jarvis2 OS 1.1.0

On the OTA20 release build, Android’s `MediaCodecList.ALL_CODECS` reported the following decoders and profile capabilities on a physical Jarvis2. These are runtime registrations. End-to-end picture and sound depend on the player, content, and HDMI equipment.

| Format | Evidence on OTA20 |
| --- | --- |
| Dolby Vision | Amlogic registers HEVC (DVHE), AVC (DVAV), and AV1 (DAV1) Dolby Vision decoders, each with a secure variant. The HEVC decoder reports DTR, STN and ST profiles. It does not list DTB (Profile 7). TV output and dual-layer disc playback remain unverified. |
| HEVC/H.265 and AV1 | Both Amlogic decoders report Main 10, HDR10 and HDR10+ profile flags. Verify actual HDR output with the TV’s signal display. |
| H.264/AVC and VP9 | Android lists hardware-accelerated Amlogic decoders and secure variants for both. |
| Other video | Android also lists MPEG-2, MPEG-4 Part 2, and VP8 decoders. |
| Dolby and DTS audio | Android lists AC-3 (Dolby Digital), E-AC-3 (Dolby Digital Plus), AC-4, DTS, DTS Express (LBR), and DTS-HD decoders. Decoder registration alone does not establish HDMI passthrough. |
| Other audio | Android lists AAC, FLAC, MP3, Opus, and Vorbis software decoders. |

## Experimental HDMI bitstream mode

The Settings switch can use Android’s automatic surround negotiation when the connected HDMI output advertises a supported encoded format. PCM-only outputs keep the switch disabled. DD+ Atmos, TrueHD/Atmos and DTS-HD/DTS:X **passthrough remain unverified** on a receiver. [Capability parser](../apps/RemoteSettings/src/app/jarvis2/remote/HdmiCaps.java)

For a video test, connect Jarvis2 directly to a compatible TV, play a sample of known profile, and check the TV’s signal display. For audio, enable passthrough in the player and check the receiver’s input format. Record the player, sample, and observed output with the result.
