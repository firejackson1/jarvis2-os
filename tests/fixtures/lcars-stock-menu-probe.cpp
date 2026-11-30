#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

#include <recovery_ui/ui.h>
#include <recovery_ui/device.h>

static bool UsesVtableFrom(const void* object, const char* path) {
  const void* vptr = nullptr;
  memcpy(&vptr, object, sizeof(vptr));
  Dl_info info{};
  const bool found = dladdr(vptr, &info);
  fprintf(stderr, "Expected %s, vtable loaded from %s (%s)\n", path,
          found ? info.dli_fname : "<unknown>",
          found && info.dli_sname ? info.dli_sname : "<unexported>");
  return found && strcmp(info.dli_fname, path) == 0;
}

int main() {
  constexpr const char* kStock = "/system/lib/librecovery_ui_onn_stock.so";
  constexpr const char* kWrapper = "/system/lib/librecovery_ui_ext.so";
  using Factory = Device* (*)();
  void* stock = dlopen(kStock, RTLD_NOW | RTLD_LOCAL);
  void* wrapper = dlopen(kWrapper, RTLD_NOW | RTLD_LOCAL);
  if (!stock || !wrapper) {
    fprintf(stderr, "Factory library failed to load: %s\n", dlerror());
    return 1;
  }
  auto stock_factory = reinterpret_cast<Factory>(dlsym(stock, "make_device"));
  auto wrapper_factory = reinterpret_cast<Factory>(dlsym(wrapper, "make_device"));
  if (!stock_factory || !wrapper_factory) return 2;
  Device* expected = stock_factory();
  Device* wrapped = wrapper_factory();
  if (!expected || !wrapped || !expected->GetUI() || !wrapped->GetUI()) return 3;
  UsesVtableFrom(expected, kStock);
  UsesVtableFrom(expected->GetUI(), kStock);
  const bool device_ok = UsesVtableFrom(wrapped, kWrapper);
  const bool ui_ok = UsesVtableFrom(wrapped->GetUI(), kWrapper);
  if (!device_ok || !ui_ok) {
    fputs("Factory returned an unexpected device or UI implementation.\n", stderr);
    return 4;
  }
  const auto& stock_items = expected->GetMenuItems();
  const auto& wrapped_items = wrapped->GetMenuItems();
  if (stock_items.empty() || stock_items != wrapped_items) {
    fputs("Stock and wrapped menu labels do not match.\n", stderr);
    return 5;
  }
  for (size_t i = 0; i < stock_items.size(); i++) {
    auto stock_action = expected->InvokeMenuItem(i);
    auto wrapper_action = wrapped->InvokeMenuItem(i);
    if (stock_action != wrapper_action) {
      fprintf(stderr, "Menu action mismatch at %zu\n", i);
      return 7;
    }
    printf("menu[%zu]=%s action=%d\n", i, stock_items[i].c_str(), int(stock_action));
  }
  for (int key : {KEY_ENTER, KEY_OK, KEY_SELECT, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT,
                  KEY_BACK, KEY_TAB, KEY_HOME, KEY_ESC, KEY_BACKSPACE, KEY_POWER,
                  KEY_VOLUMEDOWN, KEY_VOLUMEUP}) {
    const bool back_key = key == KEY_BACK || key == KEY_ESC || key == KEY_BACKSPACE;
    for (bool visible : {false, true}) {
      const int stock_action = expected->HandleMenuKey(key, visible);
      const int wrapper_action = wrapped->HandleMenuKey(key, visible);
      const int required = back_key ? Device::kNoAction : stock_action;
      printf("key=%d visible=%d stock=%d wrapped=%d expected=%d\n",
             key, int(visible), stock_action, wrapper_action, required);
      if (wrapper_action != required) {
        fprintf(stderr, "Unexpected menu key result for %d\n", key);
        return 6;
      }
    }
  }
  puts("Verified 30 key and visibility combinations against the stock and Back policies.");
  return 0;
}
