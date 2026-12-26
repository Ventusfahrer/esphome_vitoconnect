#pragma once
#include <cstdint>
#include <cstdio>
#include <string>

namespace esphome {
namespace vitoconnect {

inline bool valid_schedule_time(uint8_t value) {
    return value == 0xC0 || ((value >> 3) < 24 && (value & 7) < 6);
  }
inline std::string format_heating_schedule_slot(const uint8_t *data, bool warm_water = false) {
    if (data[0] == 0 && data[1] == 0) return {};
    char buffer[48];
    if (!valid_schedule_time(data[0]) || !valid_schedule_time(data[1])) {
      std::snprintf(buffer, sizeof(buffer), "Rohwert %02X %02X %02X", data[0], data[1], data[2]);
      return buffer;
    }
    const char *mode = nullptr;
    if (!warm_water && data[2] == 0) mode = "Aus/Standby";
    if (!warm_water && data[2] == 1) mode = "Reduziert";
    if (data[2] == 2) mode = "Normal";
    if (!warm_water && data[2] == 3) mode = "Festwert";
    if (warm_water && data[2] == 1) mode = "Oben";
    if (warm_water && data[2] == 3) mode = "Temp-2";
    char unknown[12];
    if (!mode) {
      std::snprintf(unknown, sizeof(unknown), "0x%02X", data[2]);
      mode = unknown;
    }
    std::snprintf(buffer, sizeof(buffer), "%02u:%02u-%02u:%02u %s",
                  unsigned(data[0] >> 3), unsigned(data[0] & 7) * 10,
                  unsigned(data[1] >> 3), unsigned(data[1] & 7) * 10, mode);
    return buffer;
  }

}  // namespace vitoconnect
}  // namespace esphome
