// SPDX-License-Identifier: GPL-3.0-only
// AMidi-free backend for Android 6 (API 23). AMidi was added in API 29; linking libamidi would make
// librfmcore.so impossible to load on API 23. These stubs keep the JNI/RemoteLink ABI intact: the app
// starts, but USB/BLE-MIDI links report "AMidi needs Android 10 (API 29)" instead of connecting.
#include "rfm_android.h"

#include <cstdio>
#include <cstring>

extern "C" {

void rfma_set_vm(JavaVM *) {}

int rfma_add_device(JNIEnv *, jobject, const char *, int, int, int, const char *) { return -1; }

void rfma_remove_device(int) {}

uint32_t rfma_devices_json(char *buf, uint32_t n)
{
    if (buf && n)
        buf[0] = 0;
    return 1;
}

void rfma_test_fail_writes(int) {}

uint32_t rfma_generation(void) { return 0; }

rfm_android_t *rfm_android_new(const rfm_android_cfg_t *, char *err, size_t errn)
{
    if (err && errn)
        std::snprintf(err, errn, "AMidi needs Android 10 (API 29)");
    return nullptr;
}

void rfm_android_attach(rfm_android_t *, rfm_session_t *) {}
void rfm_android_rescan(rfm_android_t *) {}
void rfm_android_pump(rfm_android_t *, uint32_t) {}
void rfm_android_wait(rfm_android_t *, uint32_t) {}

void rfm_android_stats(const rfm_android_t *, rfm_android_stats_t *st)
{
    if (st)
        std::memset(st, 0, sizeof *st);
}

void rfm_android_log_next_rx(rfm_android_t *, const char *) {}

void rfm_android_link_name(const rfm_android_t *, int, char *buf, size_t n)
{
    if (buf && n)
        buf[0] = 0;
}

void rfm_android_free(rfm_android_t *) {}

} // extern "C"
