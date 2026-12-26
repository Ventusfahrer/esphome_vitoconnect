# Changelog

## Unreleased — branch `fix/three-byte-sensors`

Prepared on 2026-11-13. These changes are not yet merged into `master`.

### Fixed

- Decode three-byte sensor values correctly (`6330dfd`).
- Keep queued write payloads alive and correct P300 response parsing (`326160f`).
- Guard P300 UART reads when no bytes are available (`8f9e6ab`).

### Added

- Per-datapoint polling intervals for sensors and binary sensors, with inherited
  hub defaults, queue backpressure and one outstanding request per datapoint
  (`f7b1733`).
- On-demand sensor response reports with RAM-only counters (`05dfbcd`).
- A P300 number for the HK1 normal room temperature at `0x2000`: 10–30 °C,
  1 °C steps, acknowledgement-triggered readback and no startup writes
  (`ac3f588`).
- Manual transmit pause and opt-in startup/timeout interlocks
  (`8f9e6ab`, `ed183ce`).
- Passive P300 recovery after sustained unsolicited `05` enquiries, plus one
  delayed startup probe if the controller remains silent
  (`2a4fcc6`, `734ef64`).
- Stable communication state getters for Home Assistant diagnostics (`b544650`).

### Validation and remaining work

- On 2026-11-13, all three regression tests passed with
  `ASAN_OPTIONS=detect_leaks=0 python3 -m unittest discover -s tests -v`.
  The tests compile and exercise C++ decoding, scheduling and P300 queue/parser
  behavior. Leak detection was disabled because LeakSanitizer cannot run under
  the sandbox's tracing environment; memory leak validation remains unverified.
- No firmware build, upload or hardware validation was performed in this task.
- Real controller checks remain required for writes, startup protection and
  recovery timing. Communication status does not establish heat pump readiness.
- Existing configurations retain default startup/timeout behavior: the new
  `start_paused` and `pause_on_timeout` options default to false.

See [tracking issues](docs/issue-drafts.md) for proposed GitHub tracking items and
[README](README.md) for configuration and operational limits.
