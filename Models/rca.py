import pandas as pd
import numpy as np
from bn_model import build_bn_model, train_bn_model, infer_bn


def discretize_data(df):
    """
    vehicle states, 'idle (True/False)', 'accleration (T/F)', 
    """
    time_ns = (df.index.values - df.index.values[0])
    df['operating_duration'] = time_ns.astype('timedelta64[s]').astype(int)

    # engine/motion states
    df['is_engine_on'] = df['Engine RPM [RPM]'] > 0
    df['is_stationary'] = df['Vehicle Speed Sensor [km/h]'] == 0
    df['is_warming_up'] = (df['Engine Coolant Temperature [Â°C]'] < 90) & (df['operating_duration'] < 900)
    df['is_stalling'] = (df['is_engine_on'] == True) & (df['Engine RPM [RPM]'] == 0)
    ratio = (df['Vehicle Speed Sensor [km/h]']/(df['Engine RPM [RPM]'] + 1e-5)) * 100
    df['fuel_efficiency'] = (ratio - ratio.min())/(ratio.max() - ratio.min())
    # Define 3 discrete bins
    bins = [0.0, 1/3, 2/3, 1.0]
    labels = ['Low', 'Medium', 'High']
    
    df['fuel_efficiency_level'] = pd.cut(
        df['fuel_efficiency'],
        bins=bins,
        labels=labels,
        include_lowest=True
    )
    
    # driver intents states
    df['is_idling'] = (df['Accelerator Pedal Position D [%]'] < 16) & (df['is_stationary'] == True)
    df['is_coasting'] = (df['Accelerator Pedal Position D [%]'] < 16) & (df['is_stationary'] == False)
    df['is_accelerating_hard'] = df['Accelerator Pedal Position D [%]'] >= 40
    df['is_accelerating_light'] = (df['Accelerator Pedal Position D [%]'] >= 16) & (df['Accelerator Pedal Position D [%]'] < 40)

    df['is_under_boost'] = df['Intake Manifold Absolute Pressure [kPa]'] > 105
    df['is_in_vaccum'] = df['Intake Manifold Absolute Pressure [kPa]'] < 55
    df['is_high_airflow'] = df['Air Flow Rate from Mass Flow Sensor [g/s]'] > 22.4
    
    df['is_iat_sensor_fault'] = df['Intake Air Temperature [Â°C]'] > 50
    df['is_pedal_sensor_fault'] = (abs(df['Accelerator Pedal Position D [%]'] - df['Accelerator Pedal Position E [%]']) > 5)
    df['is_boost_leak_suspected'] = (df['is_accelerating_hard'] == True) & (df['is_under_boost'] == False)
    df['is_map_sensor_fault'] = (df['is_idling'] == True) & (df['is_in_vaccum'] == False)
    
    # engine coolant conditions
    ec_conditions = [
        (df['Engine Coolant Temperature [Â°C]'] > 105),
        (df['Engine Coolant Temperature [Â°C]'] < 90) & (df['operating_duration'] >= 900),
        (df['Engine Coolant Temperature [Â°C]'] < 90) & (df['operating_duration'] < 900),
        (df['Engine Coolant Temperature [Â°C]'] > 90) & (df['Engine Coolant Temperature [Â°C]'] <= 105)
    ]
    ec_labels = ['High', 'Abnormal low', 'Warm Up', 'Normal']
    df['eng_coolant_state'] = np.select(ec_conditions, ec_labels, default='other')
    # Manifold absolute pressure
    map_conditions = [
        (df['Intake Manifold Absolute Pressure [kPa]'] <  55),
        (df['Intake Manifold Absolute Pressure [kPa]'] >= 55) & (df['Intake Manifold Absolute Pressure [kPa]'] <= 105),
        (df['Intake Manifold Absolute Pressure [kPa]'] > 105)
    ]
    map_labels = ['Low', 'Normal', 'High']
    df['map_state'] = np.select(map_conditions, map_labels, default='other')
    # Engine RPM [RPM]
    e_rpm_conditions = [
        (df['Engine RPM [RPM]'] >= 0) & (df['Engine RPM [RPM]'] <= 1065),
        (df['Engine RPM [RPM]'] > 1065) & (df['Engine RPM [RPM]'] <= 1685),
        (df['Engine RPM [RPM]'] > 1685)
    ]
    erpm_labels = ['Low', 'Normal', 'High']
    df['eng_rpm_state'] = np.select(e_rpm_conditions, erpm_labels, default=True)
    
    speed_conditions = [
        (df['Vehicle Speed Sensor [km/h]'] >= 0) & (df['Vehicle Speed Sensor [km/h]'] <= 20),
        (df['Vehicle Speed Sensor [km/h]'] > 20) & (df['Vehicle Speed Sensor [km/h]'] <= 60),
        (df['Vehicle Speed Sensor [km/h]'] > 60)
    ]
    speed_labels = ['Low', 'Moderate', 'High']
    df['vehicle_speed_state'] = np.select(speed_conditions, speed_labels, default='Other')
   
    iat_conditions = [
        (df['Intake Air Temperature [Â°C]'] < 15),
        (df['Intake Air Temperature [Â°C]'] >= 15) & (df['Intake Air Temperature [Â°C]'] <= 50),
        (df['Intake Air Temperature [Â°C]'] > 50)
    ]
    iat_labels = ['Low', 'Normal', 'High (Anomaly)']
    df['intake_air_temp_state'] = np.select(iat_conditions, iat_labels, default='Other')

    maf_conditions = [
        (df['Air Flow Rate from Mass Flow Sensor [g/s]'] >= 0) & (df['Air Flow Rate from Mass Flow Sensor [g/s]'] <= 10),
        (df['Air Flow Rate from Mass Flow Sensor [g/s]'] > 10) & (df['Air Flow Rate from Mass Flow Sensor [g/s]'] <= 22.4),
        (df['Air Flow Rate from Mass Flow Sensor [g/s]'] > 22.4)
    ]
    maf_labels = ['Low', 'Normal', 'High']
    df['maf_state'] = np.select(maf_conditions, maf_labels, default='Other')

    throttle_conditions = [
        (df['Absolute Throttle Position [%]'] >= 0) & (df['Absolute Throttle Position [%]'] < 50),
        (df['Absolute Throttle Position [%]'] >= 50) & (df['Absolute Throttle Position [%]'] < 80),
        (df['Absolute Throttle Position [%]'] >= 80)
    ]
    throttle_labels = ['Low', 'Normal', 'High']
    df['abs_throttle_pos_state'] = np.select(throttle_conditions, throttle_labels, default='Other')

    pedal_conditions = [
        (df['Accelerator Pedal Position D [%]'] < 16),
        (df['Accelerator Pedal Position D [%]'] >= 16) & (df['Accelerator Pedal Position D [%]'] < 40),
        (df['Accelerator Pedal Position D [%]'] >= 40)
    ]
    pedal_labels = ['Idle', 'Light Load', 'High Load']
    df['acc_pos_d'] = np.select(pedal_conditions, pedal_labels, default='Other')
        
    ambient_conditions = [
        (df['Ambient Air Temperature [Â°C]'] < 5),
        (df['Ambient Air Temperature [Â°C]'] >= 5) & (df['Ambient Air Temperature [Â°C]'] <= 30),
        (df['Ambient Air Temperature [Â°C]'] > 30)
    ]
    ambient_labels = ['Cold', 'Normal', 'Hot']
    df['amb_air_temp_state'] = np.select(ambient_conditions, ambient_labels, default='Other')    

    return df


def RCALoadData(file_path: str)-> pd.DataFrame:
    df = pd.read_csv(file_path)
    df = df.dropna()
    df['Time'] = pd.to_datetime(df['Time'], format='%H:%H:%S.%f')
    df = df.set_index('Time')
    df_resampled = df.resample('1S').mean()
    return df_resampled

def perform_rca(bn_model, sample_evidence, root_cause_nodes):
    results = []
    for node in root_cause_nodes:
        evidence = {k: v for k, v in sample_evidence.items() if k!= node}
        q = infer_bn(bn_model, evidence, [node])
        for state, prob in q[node].items():
            results.append({
                'node': node, 
                'state': state,
                'prob': prob,
                'most_likely_state': max(q[node], key=q[node].get),
                'most_likely_prob': max(q[node].values())
            })
    return pd.DataFrame(results)


