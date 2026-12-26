from pathlib import Path
import subprocess
import tempfile
import unittest


class HeatingScheduleFormatTest(unittest.TestCase):
    def test_confirmed_and_unknown_slots(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "test.cpp"
            source.write_text(r'''
#include "components/vitoconnect/text_sensor/heating_schedule_format.h"
#include <cassert>
using namespace esphome::vitoconnect;
int main() {
  const uint8_t first[] = {0x00, 0x53, 0x02};
  const uint8_t second[] = {0x53, 0xC0, 0x02};
  const uint8_t reduced[] = {0x28, 0x41, 0x01};
  const uint8_t empty[] = {0, 0, 0};
  const uint8_t empty_normal[] = {0, 0, 2};
  const uint8_t fixed[] = {0xB0, 0xC0, 0x03};
  const uint8_t unknown[] = {0x00, 0x53, 0x04};
  const uint8_t invalid[] = {0x07, 0x53, 0x02};
  assert(format_heating_schedule_slot(first) == "00:00-10:30 Normal");
  assert(format_heating_schedule_slot(second) == "10:30-24:00 Normal");
  assert(format_heating_schedule_slot(reduced) == "05:00-08:10 Reduziert");
  assert(format_heating_schedule_slot(empty).empty());
  assert(format_heating_schedule_slot(empty_normal).empty());
  assert(format_heating_schedule_slot(fixed) == "22:00-24:00 Festwert");
  const uint8_t water[] = {0x70, 0xB0, 0x02};
  const uint8_t water_top[] = {0x70, 0xB0, 0x01};
  const uint8_t water_temp2[] = {0x70, 0xB0, 0x03};
  const uint8_t water_unknown[] = {0x70, 0xB0, 0x04};
  assert(format_heating_schedule_slot(water, true) == "14:00-22:00 Normal");
  assert(format_heating_schedule_slot(water_top, true) == "14:00-22:00 Oben");
  assert(format_heating_schedule_slot(water_temp2, true) == "14:00-22:00 Temp-2");
  assert(format_heating_schedule_slot(water_unknown, true) == "14:00-22:00 0x04");
  assert(format_heating_schedule_slot(unknown) == "00:00-10:30 0x04");
  assert(format_heating_schedule_slot(invalid) == "Rohwert 07 53 02");
}
''')
            binary = Path(tmp) / "test"
            subprocess.run(["g++", "-std=c++17", "-I", str(root), str(source), "-o", str(binary)], check=True)
            subprocess.run([str(binary)], check=True)
