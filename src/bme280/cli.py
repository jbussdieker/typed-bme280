from dataclasses import dataclass

try:
    import click
    import smbus2
except ImportError:
    raise RuntimeError("Install with: pip install typed-bme280[cli]")

from typed_registers import SMBusRegisterBus

from . import BME280


@dataclass
class CLIContext:
    device: BME280


pass_context = click.make_pass_decorator(CLIContext)


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(package_name="typed-bme280")
@click.option("--bus", default=1, show_default=True, type=int)
@click.option(
    "--addr",
    default="0x76",
    show_default=True,
    type=click.Choice(["0x76", "0x77"]),
)
@click.pass_context
def main(ctx: click.Context, bus: int, addr: str) -> None:
    """BME280 CLI tool."""
    smbus = smbus2.SMBus(bus)
    ctx.call_on_close(smbus.close)

    ctx.obj = CLIContext(
        device=BME280(
            SMBusRegisterBus(smbus),
            addr=int(addr, 16),
        ),
    )


@main.command()
@pass_context
def init(ctx: CLIContext) -> None:
    ctx.device.initialize()


@main.command()
@pass_context
def read(ctx: CLIContext) -> None:
    ctx.device.initialize()
    reading = ctx.device.read()

    print(f"Temperature: {reading.temperature_c:.2f} °C")
    print(f"Pressure:    {reading.pressure_pa:.2f} Pa")
    print(f"Humidity:    {reading.humidity_rh:.2f} %RH")


@main.command()
@pass_context
def dump(ctx: CLIContext) -> None:
    print("BME280")
    print("  CALIB       ", ctx.device.calib)
    print("  CHIP_ID     ", ctx.device.chip_id)
    print("  CTRL_HUM    ", ctx.device.ctrl_hum)
    print("  CTRL_MEAS   ", ctx.device.ctrl_meas)
    print("  FIELD_DATA  ", ctx.device.field_data)
    print("  STATUS      ", ctx.device.status)
    print("  RESET       ", ctx.device.reset)
