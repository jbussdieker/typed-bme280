from dataclasses import dataclass
from typing import Self

from typed_registers import BlockRegister


@dataclass(slots=True, frozen=True)
class REG_FIELD_DATA(BlockRegister):
    ADDRESS = 0xF7
    WIDTH = 8

    temperature_adc: int
    pressure_adc: int
    humidity_adc: int

    @classmethod
    def _decode(cls, d: bytes) -> Self:
        return cls(
            pressure_adc=(d[0] << 12) | (d[1] << 4) | (d[2] >> 4),
            temperature_adc=(d[3] << 12) | (d[4] << 4) | (d[5] >> 4),
            humidity_adc=(d[6] << 8) | d[7],
        )
