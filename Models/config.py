BN_COLUMNS = [
    'is_engine_on', 'is_warming_up', 'is_idling', 'is_coasting',
    'is_accelerating_hard', 'is_accelerating_light', 'is_under_boost', 'is_in_vaccum',
    'is_high_airflow', 'is_iat_sensor_fault', 'is_pedal_sensor_fault',
    'is_boost_leak_suspected', 'is_map_sensor_fault', 'eng_coolant_state',
    'map_state', 'eng_rpm_state', 'vehicle_speed_state', 'intake_air_temp_state',
    'maf_state', 'abs_throttle_pos_state', 'acc_pos_d', 'amb_air_temp_state',
    'is_stalling', 'fuel_efficiency_level'
]

EDGE_LIST = [
    # --- Root Causes (Independent Faults and External Factors) ---
    # These nodes have no parents in this model
    # 'is_engine_on', 'is_pedal_sensor_fault', 'is_map_sensor_fault',
    # 'is_boost_leak_suspected', 'is_iat_sensor_fault', 'amb_air_temp_state'

    # --- Driver Intention & Driving Style Module ---
    ('acc_pos_d', 'is_accelerating_light'),
    ('acc_pos_d', 'is_accelerating_hard'),
    ('acc_pos_d', 'abs_throttle_pos_state'),
    ('is_pedal_sensor_fault', 'abs_throttle_pos_state'),

    # --- Engine & Motion Module ---
    ('is_engine_on', 'eng_rpm_state'),
    ('abs_throttle_pos_state', 'eng_rpm_state'),
    ('eng_rpm_state', 'vehicle_speed_state'),

    # --- Engine Temperature Module ---
    ('eng_rpm_state', 'eng_coolant_state'),
    ('amb_air_temp_state', 'eng_coolant_state'),
    ('eng_coolant_state', 'is_warming_up'),

    # --- Airflow & Pressure Module ---
    ('eng_rpm_state', 'maf_state'),
    ('abs_throttle_pos_state', 'maf_state'),
    ('maf_state', 'is_high_airflow'),
    ('maf_state', 'map_state'),
    ('is_map_sensor_fault', 'map_state'),
    ('is_boost_leak_suspected', 'map_state'),
    ('map_state', 'is_under_boost'),
    ('map_state', 'is_in_vaccum'),
    ('amb_air_temp_state', 'intake_air_temp_state'),
    ('is_iat_sensor_fault', 'intake_air_temp_state'),

    # --- Derived Driving States & Outcomes ---
    ('acc_pos_d', 'is_coasting'),
    ('vehicle_speed_state', 'is_coasting'),
    ('eng_rpm_state', 'is_idling'),
    ('vehicle_speed_state', 'is_idling'),
    ('eng_rpm_state', 'is_stalling'),
    ('map_state', 'is_stalling'),
    ('maf_state', 'is_stalling'),

    # --- Fuel Efficiency Module ---
    ('eng_coolant_state', 'fuel_efficiency_level'),
    ('maf_state', 'fuel_efficiency_level'),
    ('vehicle_speed_state', 'fuel_efficiency_level')
]