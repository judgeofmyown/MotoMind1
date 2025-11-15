# streaming data from influxDB, fetch them for each second and show real time analytics
from influxdb_client import InfluxDBClient
from collections import defaultdict
import numpy as np
import psycopg2
from datetime import datetime

client = InfluxDBClient(
    url="http://localhost:8086",
    token="PpUJWhKEwB6uC8u8aAjlMgyENTUxXvP3b_QqwoKg1LabOCgh4vRKnSVsyJfTYH0CYNxyC-19vRWY40jQlI6LJw==",
    org="sin/cos"
)

QUERY_API = client.query_api()
BUCKET = "obd_data_telematics"

def query_data():

    query = f'''
    from(bucket:"{BUCKET}")
        |> range(start: -1m)
        |> filter(fn: (r) => r["_measurement"] == "vehicle_obd")
        |> filter(fn: (r) => r["vehicle_id"] == "VHC_001")
        |> sort(columns: ["_time"], desc: false)
    '''

    result = QUERY_API.query(query=query, org="sin/cos")
    data = defaultdict(list)

    for table in result:
        for record in table.records:
            sensor = record.get_field()
            value = record.get_value()
            data[sensor].append(value)
    return data

def realTimeAnalytics():
    """
    features : 
        engineCoolantTemp
        intakeManifoldAbsPressure
        engineRpm
        speed
        intakeAirTemp
        afr_massFlow
        absThrottlePos
        ambAirTemp
        accPedalPosD
        accPedalPosE
    
    imediate/instant data visual
    |___ speed, engineRpm, fuel, temp, tire pressure,

    Derived metrics
    |___ fuel efficiency estimate
    |___ moving avg of sensor data (speed)

    Predictive signals
    |___ example “Coolant temp rising faster than usual → potential overheat” 
    
    """
    data = query_data()

    current_speed = data['speed'][-1]
    current_rpm = data['engineRpm'][-1]
    coolant_temp = data['engineCoolantTemp'][-1]
    intakeManifoldAbsPressure = data['intakeManifoldAbsPressure'][-1]
    intakeAirTemp = data['intakeAirTemp'][-1]
    afr_massFlow = data['afr_massFlow'][-1]
    absThrottlePos = data['absThrottlePos'][-1]
    ambAirTemp = data['ambAirTemp'][-1]
    accPedalPosD = data['accPedalPosD'][-1]
    accPedalPosE = data['accPedalPosE'][-1]

    avg_speed = np.mean(data['speed'][-30:])
    avg_rpm = np.mean(data['engineRpm'][-30:])
    fuel_efficieny = (current_speed / (current_rpm + 1e-5)) * 100
    throttle_mean = np.mean(data['absThrottlePos'][-10:])

    # RT anomaly 
    coolant_rise = data['engineCoolantTemp'][-1] - data['engineCoolantTemp'][0] # rise in 1 min
    overheat_warning = coolant_rise > 5 and coolant_temp > 95
    high_rpm_warning = current_rpm > 5000
    harsh_accel = (data['speed'][-1] - data['speed'][-5]) > 15
    # if unusual data seen then we can also store it (might be helpfull for maintenance)

    RTanomalyVerdict = "sample anomaly is this..." 

    data_schema = {
        "current_speed": current_speed,
        "current_rpm": current_rpm,
        "coolant_temp": coolant_temp,
        "avg_speed": avg_speed,
        "avg_rpm": avg_rpm,
        "fuel_efficieny": fuel_efficieny,
        "throttle_mean": throttle_mean,
        "anomalies": RTanomalyVerdict,
        "intakeManifoldAbsPressure": intakeManifoldAbsPressure,
        "intakeAirTemp": intakeAirTemp,
        "afr_massFlow": afr_massFlow,
        "absThrottlePos": absThrottlePos,
        "ambAirTemp": ambAirTemp,
        "accPedalPosD": accPedalPosD,
        "accPedalPosE": accPedalPosE,
    }

    # if anomaly call storeTelematics(data_schema)
    return data_schema

def storeTelematics(RTA_data, vehicle_id="VHC_001"):
    # runs every N minutes (15 - 20 mins) and stores the queried 1 min data along with the Real time analytics
    # store the data in a database, later to be used for RCA/CAPA 
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="OBDDB",
            user="postgres",
            password="tanbirjalaura"
        )
        cursor = conn.cursor()

        insert_query = """
            INSERT INTO TELEMAT summary (
                vehicle_id,
                timestamp,
                engineCoolantTemp,
                intakeManifoldAbsPressure,
                engineRpm,
                speed,
                intakeAirTemp,
                afr_massFlow,
                absThrottlePos,
                ambAirTemp,
                accPedalPosD,
                accPedalPosE
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(insert_query, (
            vehicle_id,
            datetime.utcnow(),
            RTA_data["coolant_temp"],
            RTA_data["intakeManifoldAbsPressure"],
            RTA_data["current_rpm"],
            RTA_data["current_speed"],
            RTA_data["intakeAirTemp"],
            RTA_data["afr_massFlow"],
            RTA_data["absThrottlePos"],
            RTA_data["ambAirTemp"],
            RTA_data["accPedalPosD"],
            RTA_data["accPedalPosE"],
        ))

        conn.commit()
        cursor.close()
        conn.close()

        print('Telematics data stored')
    except Exception as e:
        print(f"Erros storing data: {e}")

# data = query_data()
# for sensor, values in data.items():
#     print(f"{sensor} -> {len(values)} readings, last = {values[-1] if values else None}")
