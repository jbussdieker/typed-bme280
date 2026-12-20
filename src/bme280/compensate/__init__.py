from dataclasses import dataclass

from ..registers import REG_CALIB


@dataclass(frozen=True)
class TemperatureResult:
    celsius: float
    t_fine: int


def temperature(raw: int, calib: REG_CALIB) -> TemperatureResult:
    delta = (raw >> 4) - calib.dig_t1

    var1 = (((raw >> 3) - (calib.dig_t1 << 1)) * calib.dig_t2) >> 11

    var2 = (((delta * delta) >> 12) * calib.dig_t3) >> 14

    t_fine = var1 + var2
    temp_c = ((t_fine * 5) + 128) >> 8

    return TemperatureResult(
        celsius=temp_c / 100.0,
        t_fine=t_fine,
    )


def pressure(raw: int, calib: REG_CALIB, t_fine: int) -> float:
    var1 = t_fine - 128000

    var2 = var1 * var1 * calib.dig_p6
    var2 += (var1 * calib.dig_p5) << 17
    var2 += calib.dig_p4 << 35

    var1 = ((var1 * var1 * calib.dig_p3) >> 8) + ((var1 * calib.dig_p2) << 12)

    var1 = (((1 << 47) + var1) * calib.dig_p1) >> 33

    if var1 == 0:
        raise ZeroDivisionError(
            "Invalid pressure calibration: " "dig_p1 produced division by zero"
        )

    pressure_comp = 1048576 - raw
    pressure_comp = (((pressure_comp << 31) - var2) * 3125) // var1

    var1 = (calib.dig_p9 * (pressure_comp >> 13) * (pressure_comp >> 13)) >> 25

    var2 = (calib.dig_p8 * pressure_comp) >> 19

    pressure_comp = ((pressure_comp + var1 + var2) >> 8) + (calib.dig_p7 << 4)

    return pressure_comp / 256.0  # Pa


def humidity(raw: int, calib: REG_CALIB, t_fine: int) -> float:
    var1 = t_fine - 76800

    var2 = ((raw << 14) - (calib.dig_h4 << 20) - (calib.dig_h5 * var1) + 16384) >> 15

    var3 = (
        ((var1 * calib.dig_h6) >> 10) * (((var1 * calib.dig_h3) >> 11) + 32768)
    ) >> 10

    var3 = ((var3 + 2097152) * calib.dig_h2 + 8192) >> 14

    humidity_comp = var2 * var3

    correction = ((((humidity_comp >> 15) ** 2) >> 7) * calib.dig_h1) >> 4

    humidity_comp -= correction
    humidity_comp = max(0, min(humidity_comp, 419430400))

    return (humidity_comp >> 12) / 1024.0  # %RH
