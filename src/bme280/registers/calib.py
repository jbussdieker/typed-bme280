from typing import Self
from dataclasses import dataclass

from typed_registers import RegisterBus, BlockRegister


@dataclass(slots=True, frozen=True)
class REG_CALIB(BlockRegister):
    ADDRESS = 0x88
    WIDTH = 33

    dig_t1: int
    dig_t2: int
    dig_t3: int

    dig_p1: int
    dig_p2: int
    dig_p3: int
    dig_p4: int
    dig_p5: int
    dig_p6: int
    dig_p7: int
    dig_p8: int
    dig_p9: int

    dig_h1: int
    dig_h2: int
    dig_h3: int
    dig_h4: int
    dig_h5: int
    dig_h6: int

    @staticmethod
    def _u16(lsb: int, msb: int) -> int:
        return (msb << 8) | lsb

    @staticmethod
    def _s16(lsb: int, msb: int) -> int:
        v = (msb << 8) | lsb
        return v - 0x10000 if v & 0x8000 else v

    @staticmethod
    def _s12(v: int) -> int:
        return v - 0x1000 if v & 0x800 else v

    @staticmethod
    def _s8(v: int) -> int:
        return v - 0x100 if v & 0x80 else v

    @classmethod
    def _decode(cls, d: bytes) -> Self:
        # block1: 0x88..0xA1 => d[0]..d[25]
        # block2: 0xE1..0xE7 => d[26]..d[32]

        return cls(
            dig_t1=cls._u16(d[0], d[1]),
            dig_t2=cls._s16(d[2], d[3]),
            dig_t3=cls._s16(d[4], d[5]),
            dig_p1=cls._u16(d[6], d[7]),
            dig_p2=cls._s16(d[8], d[9]),
            dig_p3=cls._s16(d[10], d[11]),
            dig_p4=cls._s16(d[12], d[13]),
            dig_p5=cls._s16(d[14], d[15]),
            dig_p6=cls._s16(d[16], d[17]),
            dig_p7=cls._s16(d[18], d[19]),
            dig_p8=cls._s16(d[20], d[21]),
            dig_p9=cls._s16(d[22], d[23]),
            dig_h1=d[25],
            dig_h2=cls._s16(d[26], d[27]),
            dig_h3=d[28],
            dig_h4=cls._s12((d[29] << 4) | (d[30] & 0x0F)),
            dig_h5=cls._s12((d[31] << 4) | (d[30] >> 4)),
            dig_h6=cls._s8(d[32]),
        )

    @classmethod
    def read(cls, bus: RegisterBus, addr: int) -> Self:
        block1 = bus.read(addr, 0x88, 26)
        block2 = bus.read(addr, 0xE1, 7)
        return cls.from_bytes(bytes(block1 + block2))
