from flask import Flask, jsonify
from flask_socketio import SocketIO, emit
from scipy.stats import chi2
import time
import threading
from data_telematics.RTtelematics import realTimeAnalytics
import numpy as np
from collections import deque

app = Flask(__name__)
app.config['SECRET_KEY'] = 'root'
socketio = SocketIO(app, async_mode='eventlet')

SHORT_WINDOW_SIZE = 5
MEDIUM_WINDOW_SIZE = 30
LONG_WINDOW_SIZE = 300
NUM_FEATURES = 15
INPUTS = 5

# WINDOW_QUEUE = deque(maxlen=LONG_WINDOW_SIZE)

class NumpyQueue:
    def __init__(self, max_len: int, num_features: int):
        self.data = np.zeros((max_len, num_features), dtype=np.float32)
        self.max_len = max_len
        self.num_features = num_features
        self.ptr = 0
        self.isFull = False
    
    def append(self, sample):
        self.data[self.ptr] = sample
        self.ptr = (self.ptr + 1) % self.max_len
        if self.ptr == 0:
            self.isFull = True
    
    def get_last(self, n):
        if not self.isFull and self.ptr < n:
            return self.data[:self.ptr]
        idx = np.arange(self.ptr - n, self.ptr) # % maxlen
        return self.data[idx]

WINDOW_QUEUE = NumpyQueue(MEDIUM_WINDOW_SIZE, NUM_FEATURES) # reduce the size for quick development

@app.route("/")
def hello_worl():
    return "<p>Hello world</p>"

@socketio.on('connect')
def on_connect():
    print("Client connected")
    emit('server_message', {'data': 'Welcome client!'}, broadcast=False)

@app.route("/latest_telematics")
def retrive_latest_data_json():
    RTdata = realTimeAnalytics()
    return jsonify(RTdata)

def retrive_latest_data():
    """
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
        "accPedalPosE"
    """
    RTdata = realTimeAnalytics()
    npdata = np.zeros(NUM_FEATURES, dtype=np.float32)

    for i,v in enumerate(RTdata.values()):
        if isinstance(v, str):
            continue
        npdata[i] = v
    return npdata

def testMLmodel(inputs):
    time.sleep(5) 
    return 0.95

# @app.route("/first-stage-trigger")
def backgroundMLtrigger():
    """
    retrived per second data,
    analyses data, if First stage (Reat time analysis) anomalies found then analyses on which feature
    upon strong cofidence of an anomaly we will trigger ML model for a anomaly score for further anomaly detection

    We can use a Data Structure storing anomalies before triggering 

    KIS - Keep It Simple
    """
    while True:
    # get the data
        try:
            print("hello######################################################")
            data_1s_sample = retrive_latest_data()
            mean_arr = np.zeros((1, NUM_FEATURES), dtype=np.float32)
            std_arr = np.zeros((1, NUM_FEATURES), dtype=np.float32)
            z_scores = np.zeros((1, NUM_FEATURES), dtype=np.float32)
            outlier_arr = np.zeros(NUM_FEATURES, dtype=bool)
            sample_md_score = 0
            WINDOW_QUEUE.append(data_1s_sample)
            # maintain windowed data
            # while not WINDOW_QUEUE.isFull:
            #     WINDOW_QUEUE.append(data_1s_sample)
            #     time.sleep(1)

            if(WINDOW_QUEUE.isFull):
                medium_windowed_data = WINDOW_QUEUE.get_last(MEDIUM_WINDOW_SIZE)
                mean_arr[0] = medium_windowed_data[:-1].mean(axis=0)
                std_arr[0] = medium_windowed_data[:-1].std(axis=0)
                std_arr[std_arr == 0] = 1e-6
                z_scores[0] = abs((data_1s_sample - mean_arr[0]) / std_arr[0])
                # print("'''''''''''''''")
                # print("''''''''''''''' zscores : ", z_scores)

                Q1_arr = np.quantile(medium_windowed_data[:-1], 0.25, axis=0)
                Q3_arr = np.quantile(medium_windowed_data[:-1], 0.75, axis=0)
                IQR_arr = Q3_arr - Q1_arr
                outlier_arr = (data_1s_sample < Q1_arr - 1.5*IQR_arr) | (data_1s_sample > Q3_arr + 1.5*IQR_arr) # boolean
                # print("'''''''''''''''")
                # print("''''''''''''''' iqr : ", outlier_arr)

                complete_mean_arr = medium_windowed_data.mean(axis=0)
                cov_matrix = np.cov(medium_windowed_data, rowvar=False)
                # eps = 1e6
                # print("'''''''''''''''''' cov matrix", cov_matrix)
                # inv_cov_matrix = np.linalg.inv(cov_matrix)
                inv_cov_matrix = np.linalg.pinv(cov_matrix)
                diff = medium_windowed_data - complete_mean_arr
                MD = np.sqrt(np.sum(diff @ inv_cov_matrix * diff, axis=1))
                sample_md_score = MD[-1]
                # can add lag features and analyse on that

                # design philosophies
                p = 0.95
                threshold_md2 = chi2.ppf(p, NUM_FEATURES)
                threshold_md = np.sqrt(threshold_md2)

                n_outliers = 0
                for b in outlier_arr:
                    if b:
                        n_outliers+=1
                
                count_crosses_z_score_threshold=0
                crossing_z_score = []
                zs = z_scores[0]
                for i, zscore in enumerate(zs):
                    if zscore >= 2:
                        count_crosses_z_score_threshold+=1
                        crossing_z_score.append(i)
                
                # here if confidence arn't high but aren't low either we could trigger an user alert telling an inspection might be helpfull, nothing serious

                # instantanious decision
                is_triggered = False
                if (count_crosses_z_score_threshold > 2) or (n_outliers > 2) or (sample_md_score > threshold_md):
                    is_triggered = True
                
                # temporal decision
                # will do later
                # last_n_data = WINDOW_QUEUE.get_last(10)
                print(count_crosses_z_score_threshold, n_outliers, sample_md_score)
                if is_triggered:
                    # run ML model
                    inputs = WINDOW_QUEUE.get_last(10)
                    # [1] trigger frontend for model predictions
                    print("EMITTING start")
                    socketio.emit('server_message', {'data': 'faulty data infered, trigerring model.'})
                    print("EMITTING end")
                    # [2] call model after step [1]
                    results = testMLmodel(inputs)
                    print("EMITTING start")
                    socketio.emit('server_message', {'data': f"{results} , this is the output of the ML modle inference."})
                    print("EMITTING end")
            else:
                print(f"filling queue... {WINDOW_QUEUE.ptr}/{WINDOW_QUEUE.max_len}")
        except Exception as e:
            print(f"error in background MLtrigger, {e}")
            import traceback
            traceback.print_exc()
        
        socketio.sleep(1)

socketio.start_background_task(backgroundMLtrigger)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True, use_reloader=False, allow_unsafe_werkzeug=True)