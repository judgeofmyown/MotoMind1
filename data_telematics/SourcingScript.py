import time, random
from datetime import datetime, timezone
from influxdb_client import InfluxDBClient, Point

# connect to InfluxDB
client = InfluxDBClient(
    url="http://localhost:8086",
    token="PpUJWhKEwB6uC8u8aAjlMgyENTUxXvP3b_QqwoKg1LabOCgh4vRKnSVsyJfTYH0CYNxyC-19vRWY40jQlI6LJw==",
    org="sin/cos"
)
write_api = client.write_api()
bucket = "obd_data_telematics"

def generate_data():
    pass

while True:
    # can add more data (synthethic) but wont be used by ML model as these weren't in the training dataset
    engineCoolantTemp = random.uniform(-40, 125)
    intakeManifoldAbsPressure = random.uniform(10, 250)
    engineRpm = random.uniform(600, 6500)
    speed = random.uniform(0, 200)
    intakeAirTemp = random.uniform(-40, 100)
    afr_massFlow = random.uniform(0, 200)
    absThrottlePos = random.uniform(0, 100)
    ambAirTemp = random.uniform(-20, 60)
    accPedalPosD = random.uniform(0, 100)
    accPedalPosE = random.uniform(0, 100)

    point = (
        Point("vehicle_obd")
        .tag("vehicle_id", "VHC_001")
        .field("engineCoolantTemp", engineCoolantTemp)
        .field("intakeManifoldAbsPressure", intakeManifoldAbsPressure)
        .field("engineRpm", engineRpm)
        .field("speed", speed)
        .field("intakeAirTemp", intakeAirTemp)
        .field("afr_massFlow", afr_massFlow)
        .field("absThrottlePos", absThrottlePos)
        .field("ambAirTemp", ambAirTemp)
        .field("accPedalPosD", accPedalPosD)
        .field("accPedalPosE", accPedalPosE)
        .time(datetime.now(timezone.utc))
    )

    write_api.write(bucket=bucket, org="sin/cos", record=point)
    print(f"//Data written//")
    time.sleep(1)



