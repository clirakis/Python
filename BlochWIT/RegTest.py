from WITSensor import WITSensor

if __name__ == "__main__":
    import time

    sensor = WITSensor()
    sensor.start()

    try:
        while True:
            data = sensor.getData()

            if data is not None:
                print(data["rpy"])

            time.sleep(0.1)

    except KeyboardInterrupt:
        pass

    finally:
        sensor.stop()
        sensor._thread.join()
