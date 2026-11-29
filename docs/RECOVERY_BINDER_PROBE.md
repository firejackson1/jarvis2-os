# Recovery Binder probe on the stock kernel

The decoded stock GKI from build 14657224 booted in an ARM64 QEMU
`virt` guest. A static ARM32 init mounted binderfs on a RAM filesystem
and created the same two device aliases that Recovery and its proposed HIDL
service need. Both devices answered the `0xc0046209` version ioctl with
protocol 8. The ARM32 process claimed separate context managers on the
ordinary and hardware nodes. The driver rejected a second claim on the
hardware node with `EBUSY`.

The guest had no disk, network, host device mappings or Bluetooth controller.
This covers the kernel ABI and device aliases. The signed
`hwservicemanager`, Android property service, Recovery SELinux policy,
vendor HAL, remote pairing and physical input each need separate validation.

## Reproduce the guest test

Use the [decoded reference GKI](KERNEL_SOURCE_PROVENANCE.md#compare-against-the-google-ci-artifacts)
and the NDK r23 checkout from the [pinned GKI manifest](../manifests/kernel-gki-14657224.xml).
Set `kernel` to the absolute path to the decoded `Image` and `ndk_src` to
the absolute path to the `prebuilts/ndk-r23` checkout. Save the two source
blocks below as `init.c` and `pack.py` in a fresh directory.

Run the following commands from that directory. The executed host used
Python 3.13.5 and `qemu-system-aarch64` 11.1.3.

```sh
set -eu
test "$(git -C "$ndk_src" rev-parse HEAD)" = 19ac7e4eded12adb99d4f613490dde6dd0e72664
printf '%s  %s\n' fa0e41460aee03c8c16ad4e21e94b90587286327f5ed32f35f7597066c279444 "$kernel" |
    sha256sum -c --strict
compiler="$ndk_src/toolchains/llvm/prebuilt/linux-x86_64/bin/armv7a-linux-androideabi31-clang"
"$compiler" -static -Os -Werror -Wall -Wextra -Wl,--build-id=sha1 -o init.arm init.c
python3 -B pack.py "$PWD"
sha256sum -c --strict <<'DIGESTS'
6a45f0af223b9161b78ce1b19a777eb3d41039b9f86af07a96a2781050b52913  init.c
c64c75c3f214b301b5e852fb41f71acb1263bc579ade5785f814bea120e8176e  pack.py
8d32df4a9aca3adf7b7780bcf85363e743c32dce742c7cb60db48d3f2295c61f  init.arm
9977f3c51bbdc26b5e91c9b4187ba4794a2a4437ddf1f368c8f240251403677e  probe-initramfs.cpio.gz
DIGESTS
timeout -k 3s 55s qemu-system-aarch64 -M virt -cpu cortex-a57 -m 256 -smp 1 \
    -nodefaults -display none -serial stdio -monitor none -nic none -no-reboot \
    -kernel "$kernel" -initrd probe-initramfs.cpio.gz \
    -append 'console=ttyAMA0 earlycon=pl011,0x09000000 loglevel=4 rdinit=/init panic=2' \
    > serial.log 2>&1
grep -F 'JARVIS2_BINDER_GUEST_PASS ARM32 handshake and separate context managers' serial.log
```

The successful serial log contained these lines.

```text
/dev/binder ioctl 0xc0046209 protocol=8
/dev/hwbinder ioctl 0xc0046209 protocol=8
binder: BINDER_SET_CONTEXT_MGR already set
JARVIS2_BINDER_GUEST_PASS ARM32 handshake and separate context managers
```

## Signed service-manager follow-up

A second guest used the ARM32 `hwservicemanager` from the signed Android
trial and the [separate Bluetooth linker section](PERSISTENT_FEATURES.md#isolated-bluetooth-namespace-and-vendor-library-lookup).
The probe verified protocol 8 and compared startup with and without the exact
Android platform and system-ext `hwservice_contexts` files.

- With both files absent, the manager reported a SELinux handle failure and
  exited. A probe could claim the vacant hardware Binder context afterward.
- With both files present, the manager logged both context paths and stayed
  alive. The driver refused a competing hardware context claim with `EBUSY`.
  The same guest still reported missing VINTF manifests and `/dev/urandom`.

Libsepol 3.8.1 separately evaluated the exact signed Recovery policy. With
the expected labels, it resolves the init transition to `hwservicemanager`,
permits the manager to use the hwbinder node and set its readiness property,
and permits the Bluetooth HAL domain to call the manager and add/find its
declared hardware service. The signed Recovery ramdisk lacks both context
files. The guest did not load the Recovery policy or start the Bluetooth HAL.
Startup needs to be verified with the actual labels, policy, property service
and HAL. [Guest and policy receipt](../manifests/148a63d-recovery-hidl-manager-guest.json)

## Recovery init with SELinux enforcing

The stock kernel also booted the signed Recovery ramdisk through second-stage
init. With the original Recovery policy, init could create the hwbinder
alias, but SELinux denied relabeling the added manager and linker on
`rootfs`. Adding only `genfscon` paths in a lab policy left the files
labeled `rootfs` on readback.

The working guest again booted stock GKI, with a guest-only policy and init
archive derived from the signed Recovery. It kept the original Recovery
library path, gave the manager's private libraries and directories dedicated
types, and allowed init to label the added files. It put the signed manager
at `/system/system_ext/bin/hwservicemanager`, a path the HIDL library checks.
Init labeled each dependency before labeling the containing directories.
The two Android hardware service context files and the bootstrap linker
completed the manager's inputs.

Recovery init observed `hwservicemanager.ready=true` and the manager stayed
running on two boots, with SELinux enforcing. The ordinary Binder manager and
Fastboot AIDL service also started. The charger's linker probe logged a read
denial on the added directory, so the namespace layout still needs review.
The guest experiment has no source neverallow check. It did not repeat the
independent context-ownership control under enforcing policy or start the
Bluetooth HAL. [Enforcing guest receipt](../manifests/148a63d-recovery-enforcing-manager-guest.json)

## Stock Bluetooth service registration

The next guest started the exact stock ARM32 Bluetooth HAL as the Bluetooth
user when the signed HIDL manager reported ready. It used the local stock
vendor VINTF declaration, isolated libraries and guest-only labels and
client permissions. It preserved the original Recovery VINTF directory.
An earlier attempt to add the Android system VINTF file there prevented
Fastboot AIDL from registering. Removing that file restored Fastboot AIDL
in both controls.

The client below used the generated HIDL 1.0 to 1.2 manager headers and
pinned ARM32 NDK. It listed both Bluetooth interfaces and called
`IBase::ping()` successfully on each. With HAL startup and lazy interface
activation disabled, the same client reported both interfaces absent.
The guest never called the controller's initialization method and had no
Bluetooth device mapped. This test leaves production policy, controller
initialization, bond storage and HID pairing open.
[Registration evidence](../manifests/148a63d-recovery-bluetooth-registration-guest.json)

```cpp
#include <android/hidl/manager/1.2/IServiceManager.h>
#include <hidl/ServiceManagement.h>
#include <cstdio>

int main() {
    const auto manager = android::hardware::defaultServiceManager1_2();
    if (manager == nullptr) {
        std::puts("J2_HCI_QUERY_NO_MANAGER");
        return 1;
    }
    auto listed = manager->list([](const auto& interfaces) {
        for (const auto& entry : interfaces) std::printf("J2_HIDL_REGISTERED %s\n", entry.c_str());
    });
    if (!listed.isOk()) {
        std::printf("J2_HCI_QUERY_LIST_ERROR %s\n", listed.description().c_str());
        return 2;
    }
    bool reachable = false;
    for (const char* descriptor : {"android.hardware.bluetooth@1.0::IBluetoothHci",
                                   "android.hardware.bluetooth@1.1::IBluetoothHci"}) {
        auto response = manager->get(descriptor, "default");
        if (!response.isOk()) {
            std::printf("J2_HCI_QUERY_LOOKUP_ERROR %s %s\n", descriptor, response.description().c_str());
            continue;
        }
        const android::sp<android::hidl::base::V1_0::IBase> service = response;
        if (service == nullptr) {
            std::printf("J2_HCI_QUERY_ABSENT %s\n", descriptor);
            continue;
        }
        auto ping = service->ping();
        std::printf("J2_HCI_QUERY_PING %s %s\n", descriptor, ping.isOk() ? "ok" : "failed");
        reachable |= ping.isOk();
    }
    return reachable ? 0 : 3;
}
```

## Initialization without a controller

The Bluetooth 1.1 service returned `INITIALIZATION_ERROR` through its
callback in an enforcing Recovery guest without `/dev/ttyS1`. The client
used the platform C++ ABI for the generated HIDL callback interfaces.
It received no packets. `close()` and a direct service ping both succeeded
after the failure.

A follow-up client made two attempts in the same boot and observed the same
result on each. Recovery's Fastboot AIDL service also started. The test
shows how the HAL reports a failed initialization and whether it stays
responsive in that guest. The guest had no physical controller, and the
test does not establish the hardware startup sequence or the reason for
every vendor initialization error.
[Missing-controller receipt](../manifests/148a63d-recovery-bluetooth-missing-controller.json)

## Probe sources

`init.c`

```c
#include <errno.h>
#include <fcntl.h>
#include <linux/android/binder.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/ioctl.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <unistd.h>

static void require(int good, const char *operation) {
    if (good) return;
    perror(operation);
    puts("JARVIS2_BINDER_GUEST_FAIL");
    fflush(NULL);
    reboot(RB_POWER_OFF);
    _exit(1);
}

static int binder_version(const char *node) {
    int fd = open(node, O_RDWR | O_CLOEXEC);
    require(fd >= 0, node);
    struct binder_version version = {0};
    require(ioctl(fd, BINDER_VERSION, &version) == 0, "BINDER_VERSION");
    printf("%s ioctl %#lx protocol=%d\n", node, (unsigned long)BINDER_VERSION,
           version.protocol_version);
    require(version.protocol_version == BINDER_CURRENT_PROTOCOL_VERSION, "Binder protocol");
    return fd;
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    require(sizeof(void *) == 4, "expected ARM32 process");
    require(mount("tmpfs", "/dev", "tmpfs", MS_NOSUID, "mode=0755") == 0, "guest tmpfs");
    require(mkdir("/dev/binderfs", 0755) == 0, "guest binderfs directory");
    require(mount("binder", "/dev/binderfs", "binder", MS_NOSUID, "") == 0, "guest binderfs");
    require(symlink("/dev/binderfs/binder", "/dev/binder") == 0, "binder alias");
    require(symlink("/dev/binderfs/hwbinder", "/dev/hwbinder") == 0, "hwbinder alias");
    int binder = binder_version("/dev/binder");
    int hwbinder = binder_version("/dev/hwbinder");
    int flags = 0;
    require(ioctl(binder, BINDER_SET_CONTEXT_MGR, &flags) == 0, "ordinary Binder context manager");
    require(ioctl(hwbinder, BINDER_SET_CONTEXT_MGR, &flags) == 0, "hardware Binder context manager");
    const int duplicate = open("/dev/hwbinder", O_RDWR | O_CLOEXEC);
    require(duplicate >= 0, "duplicate hwbinder open");
    require(ioctl(duplicate, BINDER_SET_CONTEXT_MGR, &flags) == -1 && errno == EBUSY,
            "duplicate hwbinder context manager");
    require(close(duplicate) == 0 && close(hwbinder) == 0 && close(binder) == 0, "Binder close");
    puts("JARVIS2_BINDER_GUEST_PASS ARM32 handshake and separate context managers");
    sync();
    reboot(RB_POWER_OFF);
    _exit(0);
}
```

`pack.py`

```python
import gzip
from pathlib import Path
import sys

work = Path(sys.argv[1])
def entry(name, ino, mode, data=b"", rmajor=0, rminor=0):
    filename = name.encode() + b"\0"
    fields = (ino,mode,0,0,1,0,len(data),0,0,rmajor,rminor,len(filename),0)
    body = b"070701" + b"".join(f"{value:08x}".encode() for value in fields) + filename
    body += b"\0" * (-len(body) % 4)
    return body + data + b"\0" * (-len(data) % 4)
archive = b"".join((
    entry("dev", 1, 0o40755),
    entry("dev/console", 2, 0o20600, rmajor=5, rminor=1),
    entry("init", 3, 0o100755, (work/"init.arm").read_bytes()),
    entry("TRAILER!!!", 0, 0),
))
(work/"probe-initramfs.cpio.gz").write_bytes(gzip.compress(archive, mtime=0))
```
