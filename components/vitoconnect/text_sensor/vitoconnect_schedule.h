#pragma once
#include "esphome/components/text_sensor/text_sensor.h"
#include "../vitoconnect_datapoint.h"
#include "heating_schedule_format.h"
#include <cstdio>
#include <string>

namespace esphome {
namespace vitoconnect {

class HeatingScheduleText;

class HeatingScheduleSlot : public Datapoint {
 public:
  void init(HeatingScheduleText *owner, uint8_t index, uint16_t address) {
    owner_ = owner;
    index_ = index;
    setAddress(address);
    setLength(3);
  }
  void decode(uint8_t *data, uint8_t length, Datapoint *dp = nullptr) override;
 protected:
  HeatingScheduleText *owner_{nullptr};
  uint8_t index_{0};
};

class HeatingScheduleText : public text_sensor::TextSensor {
 public:
  void set_warm_water(bool warm_water) { warm_water_ = warm_water; }
  void set_base_address(uint16_t address) {
    for (uint8_t i = 0; i < 8; ++i) slots_[i].init(this, i, address + i);
  }
  Datapoint *get_slot(uint8_t index) { return &slots_[index]; }

  void receive(uint8_t index, const uint8_t *data, uint8_t length) {
    if (index >= 8 || length != 3) return;
    values_[index] = format_heating_schedule_slot(data, warm_water_);
    received_ |= uint8_t(1u << index);
    if (received_ != 0xFF) return;
    std::string result;
    for (const auto &value : values_) {
      if (value.empty()) continue;
      if (!result.empty()) result += "; ";
      result += value;
    }
    if (result.empty()) result = "Keine Zeitphase";
    if (result == last_published_) return;
    last_published_ = result;
    publish_state(result);
  }

 protected:
  HeatingScheduleSlot slots_[8];
  bool warm_water_{false};
  std::string values_[8];
  std::string last_published_;
  uint8_t received_{0};
};

inline void HeatingScheduleSlot::decode(uint8_t *data, uint8_t length, Datapoint *) {
  if (owner_) owner_->receive(index_, data, length);
}

}  // namespace vitoconnect
}  // namespace esphome
