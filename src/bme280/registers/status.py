from dataclasses import dataclass
from typing import Self

from typed_registers import ByteRegister


@dataclass(slots=True, frozen=True)
class REG_STATUS(ByteRegister):
    ADDRESS = 0xF3

    measuring: bool = False
    im_update: bool = False

    def to_byte(self) -> int:
        return (int(self.measuring) << 3) | int(self.im_update)

    @classmethod
    def from_byte(cls, b: int) -> Self:
        return cls(
            measuring=bool(b & 0x08),
            im_update=bool(b & 0x01),
        )
