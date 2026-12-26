# Vitoconnect for ESPHome

Integration of Viessmann Optolink protocols [GWG], KW and P300 into [ESPHome]. This component is named after the cloud reading unit of Viessmann: Vitoconnect.

## Usage

For usage, simply add the following to your config file. Example: V200WO1.
Address, length and post processing can be retrieved from <https://github.com/openv/openv/wiki/Adressen>. Length of 2 bytes is by default interpreted as int16, 4 bytes as uint32. Both values are then converted to float.

```yaml
external_components:
  - source: github://dannerph/esphome_vitoconnect

esphome:
  name: viessmann-reader
  friendly_name: vitoconnect

esp32:
  board: esp32doit-devkit-v1

# esp8266:
  # board: nodemcuv2

uart:
  - id: uart_vitoconnect
    rx_pin: GPIO16              # ESP32 RX2
    tx_pin: GPIO17              # ESP32 TX2
    #rx_pin: GPIO03             # ESP8266 RX
    #tx_pin: GPIO01             # ESP8266 TX
    baud_rate: 4800
    data_bits: 8
    parity: EVEN
    stop_bits: 2
    # debug:
    #   direction: BOTH
    #   dummy_receiver: false
    #   after:
    #     delimiter: [0x06]
    #   sequence:
    #     - lambda: UARTDebug::log_hex(direction, bytes, ':');

vitoconnect:
  uart_id: uart_vitoconnect
  protocol: P300                # set protocol to GWG, KW or P300
  update_interval: 30s

sensor:
  - platform: vitoconnect
    name: "Außentemperatur"
    address: 0x01C1             # vitoconnect: address of the value
    length: 2                   # vitoconnect: length of the value
    unit_of_measurement: "°C"
    accuracy_decimals: 1
    filters:
      - multiply: 0.1
  - platform: vitoconnect
    name: "Betriebsstunden Verdichter"
    address: 0x0580
    length: 4
    unit_of_measurement: "h"
    accuracy_decimals: 1
    filters:
      # - multiply: 0.000277777777777778 # use multiply filter for ESP8266
      - lambda: return x / 3600.0;
  - platform: vitoconnect
    name: "Brennerleistung"
    address: 0xA38F
    length: 1
    unit_of_measurement: "%"
    accuracy_decimals: 1
    filters:
      - multiply: 0.5
binary_sensor:
  - platform: vitoconnect
    name: "Status Verdichter"
    address: 0x0400
```

Tested with OptoLink ESP32 adapter from here:
<https://github.com/openv/openv/wiki/Bauanleitung-ESP32-Adafruit-Feather-Huzzah32-and-Proto-Wing>

## Credits

Built based on [VitoWifi] by [Bert Melis] and inspired by [vitowifi_esphome] by [Philipp Hack].

## License

MIT License
Copyright (c) 2025 Philipp Danner

## Support Development

### Paypal

[![](https://www.paypalobjects.com/en_US/i/btn/btn_donateCC_LG.gif)](https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=848P2G8EA68PJ)

[ESPHome]: https://esphome.io/
[VitoWifi]: https://github.com/bertmelis/VitoWifi
[vitowifi_esphome]: https://github.com/phha/vitowifi_esphome
[Bert Melis]: https://github.com/bertmelis
[Philipp Hack]: https://github.com/phha
[GWG]: README_GWG.md
## Per-sensor polling intervals

Both `sensor` and `binary_sensor` accept an optional `update_interval`:

```yaml
vitoconnect:
  uart_id: uart_vitoconnect
  protocol: P300
  update_interval: 30s  # Default for datapoints without their own interval.

sensor:
  - platform: vitoconnect
    name: Thermal heating energy
    address: 0x1640
    length: 4
    update_interval: 5min
    unit_of_measurement: kWh
    filters:
      - multiply: 0.1

binary_sensor:
  - platform: vitoconnect
    name: Compressor running
    address: 0x0480
    update_interval: 10s
```

Intervals must be positive durations in milliseconds or greater; `never` is not
supported. All datapoints are initially due after setup. Each subsequent interval
runs from the last successful enqueue, not from response completion. Sensors
without an override inherit the hub interval. The loop checks due datapoints,
so a 10-second sensor works with a 30-second hub interval.

Only one request per datapoint may be outstanding. Full queues are retried as
space becomes available; datapoints are not silently dropped. Successful replies
and protocol error callbacks both release the pending flag. Missed intervals do
not generate catch-up requests. Communication speed and protocol timeouts can
delay a measurement beyond its configured interval. The scheduler does not change
protocol timeout/recovery behavior; it waits for the protocol callback before
re-enqueueing a pending datapoint. Unsigned elapsed-time arithmetic handles
`millis()` rollover.

Local regression checks: `python3 -m unittest discover -s tests -v` (requires g++).

## On-demand sensor report

Give the hub an `id`, then call `id(your_hub).print_sensor_report()` from a
template button lambda. The report logs a summary and one line per configured
Optolink sensor (including binary sensors), paced at 150 ms per line. Sensor names
are registered automatically by code generation. It does not initiate any reads.

Successful replies, protocol error callbacks, last success time and pending state
are kept **only in RAM**. No preferences, EEPROM or flash writes are performed;
all statistics reset on reboot. A report can be requested after opening the logs,
without recording the preceding five minutes. Allow at least six minutes after
boot to observe the configured five-minute sensors twice.

Each line includes address, name, status, success/error counts, last-success age
in seconds, interval, pending state and last protocol error code (0 if none).
`KEINE_ANTWORT` means no successful reply since boot, `FEHLER` means the most
recent completed request failed, `VERALTET` means the last successful reply is
older than twice the configured interval, otherwise `OK`. Historical errors stay
counted even after recovery. Pending requests include time spent in the queue.
The summary counts sensors with any successful reply, which does not imply all
are currently healthy. Lines reflect live counters during report output.
Ages use the 32-bit millisecond timer (wraps after about 49.7 days); an outage
lasting a full timer cycle is outside its age detection range. Communication
success does not validate the physical meaning or scaling of a datapoint.

## Room setpoint number (local addition)

`number.vitoconnect` supports the HK1 normal room setpoint (`address: 0x2000`) and party temperature (`address: 0x2022`, hardware write validation pending) with signed LE16 tenths of °C, range 10–30 °C and step 1 °C. It uses the existing P300 write queue and polls every 60s by default (`update_interval` may be set). Write acknowledgements trigger readback; only read responses publish state. No startup writes or restored setpoint are used. Failed/full-queue writes log a warning without publishing the requested value. Other protocols reject writes. This addition has been tested with a fake transport; hardware write validation is pending.


### Startup protection and passive P300 recovery

Optional hub configuration:

```yaml
vitoconnect:
  # Keep your existing id, uart_id, protocol and polling interval.
  protocol: P300
  start_paused: true
  pause_on_timeout: true
  recovery_delay: 120s
```

`start_paused` and `pause_on_timeout` default to false. Without `recovery_delay`,
a pause requires explicit release with `set_communication_paused(false)`.
With `recovery_delay`, automatic startup/timeout pauses wait passively for
unsolicited `0x05` enquiries. The delay starts at the first enquiry and must
elapse with regular enquiries. A gap exceeding 5 seconds or any other received
byte restarts that observation. Resume requires a fresh enquiry after the delay;
a timer alone cannot resume this passive path. P300 initialization then sends
`16 00 00` directly, without a preceding `04` reset. Failed communication
returns to the pause through the next request timeout. Recovery is supported
only for P300; other protocols retain manual release.

An explicit call to `set_communication_paused(true)` holds the pause manually,
including when already paused, and disables automatic recovery for that pause.
The pause rejects writes, cancels pending requests without replaying writes,
and continues consuming RX for UART debug logging. Timeout cancellation is
applied after the protocol callback returns and before the next protocol loop.

This cannot predict a controller power outage: an active transaction may remain
until its timeout is detected. Regular `05` enquiries establish serial-interface
readiness, not completion of the entire controller startup. The 120-second delay
is an initial conservative setting, not yet validated on the user's controller.

ESP-only reboot fallback: If no `05` was received during the initial
`recovery_delay` after component setup, exactly one reset probe (`04`) is
allowed. It waits up to 5 seconds for `05`, then initializes P300 normally.
If the probe fails, the timeout pause returns to passive waiting; no further
timer-triggered probe is armed until the next ESP startup. Receiving any `05`
during the initial wait disables this fallback and selects the passive path.
This accommodates a running controller left in P300 across an ESP reboot.
The timer does not prove controller readiness; if both devices start together
and the controller remains silent beyond the wait, one probe can still occur
during its boot. Hardware validation remains pending.

### Communication diagnostics

`get_communication_state()` exposes stable values for template text sensors:
`not_initialized`, `startup_wait`, `waiting_for_05`, `safety_wait`, `paused`,
`connecting`, `communicating`, `communication_error`.
`is_communication_active()` is true after a validated datapoint response and
false after an error or pause. These describe serial communication, not heat
pump readiness. Between requests, the last confirmed status is retained;
a power loss is not detected until a transaction fails. Explicit pause APIs
still work for configurations that need manual control.
