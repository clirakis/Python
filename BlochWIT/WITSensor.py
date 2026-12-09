"""
 ####################################################################
  WITSensor.py

  Class to interface to WIT 9DOF sensor using bluetooth


  Modified   By   Reason
  --------   --   ------
  08-Dec-26  CBL  Original

  References:
  
  Notes:

  ####################################################################
"""
import asyncio
import threading
from bleak import BleakScanner, BleakClient
from WT901 import WT901


class WITSensor:
    """Threaded interface to the WT901 Bluetooth sensor."""

    UUID = "0000ffe4-0000-1000-8000-00805f9a34fb"

    def __init__(self, name="WT901BLE68"):
        self.name = name
        self.wit = WT901()

        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None

        self._connected = False
        self._sample = None

    def start(self):
        """Start Bluetooth acquisition."""

        if self._thread is not None:
            if self._thread.is_alive():
                return

        self._stop.clear()

        self._thread = threading.Thread(
            target=self._run,
            daemon=True
        )
        self._thread.start()

    def stop(self):
        """Request termination of acquisition."""

        self._stop.set()

    def _run(self):
        """Entry point for the acquisition thread."""

        try:
            asyncio.run(self._acquire())
        except Exception as e:
            print("WIT error:", e)

    async def _acquire(self):
        """Bluetooth acquisition loop."""

        device = await BleakScanner.find_device_by_name(
            self.name, timeout=15
        )

        if device is None:
            print("Sensor not found")
            return

        if self._stop.is_set():
            return

        async with BleakClient(device) as client:

            await client.start_notify(
                self.UUID,
                self._notification
            )

            self._connected = True

            try:
                while (not self._stop.is_set()
                       and client.is_connected):

                    await asyncio.sleep(0.1)

            finally:
                self._connected = False

                if client.is_connected:
                    await client.stop_notify(self.UUID)

    def _notification(self, sender, data):
        """Decode and preserve latest measurements."""

        self.wit.DoIt(data)

        with self._lock:
            self._sample = {
                "acc": tuple(self.wit.acc),
                "w":   tuple(self.wit.w),
                "rpy": tuple(self.wit.rpy)
            }

    def getData(self):
        """Return a snapshot of the latest measurements."""

        with self._lock:
            if self._sample is None:
                return None

            return self._sample.copy()

    def isConnected(self):
        return self._connected
