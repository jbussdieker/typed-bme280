import time

from typed_registers import RegisterBus
from ..registers import (
    REG_CTRL_HUM,
    REG_CTRL_MEAS,
    REG_RESET,
    REG_STATUS,
)

RESET_COMMAND = 0xB6


def _soft_reset(
    bus: RegisterBus,
    addr: int,
    *,
    timeout: float = 1.0,
    poll_interval: float = 0.005,
) -> None:
    REG_RESET(RESET_COMMAND).write(bus, addr)

    time.sleep(0.01)

    deadline = time.monotonic() + timeout

    while REG_STATUS.read(bus, addr).im_update:
        if time.monotonic() >= deadline:
            raise TimeoutError("Timed out waiting for BME280 calibration data")

        time.sleep(poll_interval)


def _set_defaults(bus: RegisterBus, addr: int) -> None:
    ctrl_hum = REG_CTRL_HUM(osrs_h=1)
    ctrl_hum.write(bus, addr)

    ctrl_meas = REG_CTRL_MEAS(
        osrs_t=1,
        osrs_p=1,
        mode=0,
    )
    ctrl_meas.write(bus, addr)
