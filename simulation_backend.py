#!/usr/bin/python3
"""Safe transmitter backend used to exercise Pi-Somfy without RF hardware."""


class SimulationTransmitter:
    """Accept RTS frames without touching GPIO, SPI, or the radio."""

    is_simulation = True

    def __init__(self):
        self.transmissions = []

    def set_idle_low(self):
        pass

    def transmit(self, frame, repetition):
        # Keep a copy for diagnostics/tests because Shutter reuses its bytearray.
        self.transmissions.append((bytes(frame), repetition))
