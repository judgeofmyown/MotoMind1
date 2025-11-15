import React, { useEffect, useState } from "react";
import { View, Text, ScrollView, StyleSheet, TouchableOpacity  } from "react-native";
import { LineChart } from "react-native-chart-kit";
import { AnimatedCircularProgress } from 'react-native-circular-progress';

const maxValues = {
    rpm: 7000,
    speed: 200,
    throttle: 100,
    coolant: 120
};

const TelemetryDashboard = () => {
    const [data, setData] = useState({})
     const [selectedMetric, setSelectedMetric] = useState(null);

    // const metrics = [
    //     { key: "rpm", label: "Engine RPM", value: data.avg_rpm, size: 220, width: 20 },
    //     { key: "speed", label: "Speed (km/h)", value: data.avg_speed, size: 160, width: 16 },
    //     { key: "throttle", label: "Throttle (%)", value: data.throttle_mean, size: 120, width: 12 },
    //     { key: "coolant", label: "Coolant Temp (°C)", value: data.coolant_temp, size: 80, width: 10 },
    // ];

    useEffect(() => {
        const fetchData = async () => {
            try {
                const res = await fetch("http://192.168.31.40:5000/latest_telematics")
                const json = await res.json()
                setData(json)
                // setHistory((prev) => [...prev.slice(-29), { ...json, time: Date.now() }]);
                console.log(data)
                // console.log(data["engineRpm"])
            } catch (e) {
                console.error(e);
            }
        };

        fetchData()
        const interval = setInterval(fetchData, 1000)
        return () => clearInterval(interval);
    }, []);

    const calcFill = (value, max) => {
        const val = Number(value);
        return isFinite(val) ? Math.min((val/max)*100, 100) : 0;
    };

    const getColor = (metric, value) => {
        switch(metric) {
            case "rpm":
                return value > 6000 ? "red" : value > 3500 ? "#0c5a0fff" : "#4CAF50";
            case "speed":
                return "#2196F3";
            case "throttle":
                return "#FF9800";
            case "coolant":
                return value > 90 ? "red": "#00BCD4";
            default:
                return "#888";
        }
    }

    return (
    <ScrollView style={styles.container}>
      {/* ---- Title ---- */}
      {/* <Text style={styles.title}>Vehicle Telemetry</Text> */}

      {/* ---- Concentric Circles ---- */}
      <View style={styles.circleRow}>
            <View style={styles.circleStack}>
        {/* Outer to inner circles */}
        <TouchableOpacity activeOpacity={0.8} onPress={() => setSelectedMetric(selectedMetric == "rpm" ? null:"rpm")}>
          <AnimatedCircularProgress
            size={220}
            width={20}
            // fill={calcFill(data.avg_rpm, maxValues.rpm)}
            fill={45}
            tintColor={getColor("rpm", data.avg_rpm)}
            backgroundColor="#eee"
          />
        </TouchableOpacity>

        <TouchableOpacity
          activeOpacity={0.8}
          style={styles.innerCircle}
          onPress={() => setSelectedMetric(selectedMetric == "speed" ? null:"speed")}
        >
          <AnimatedCircularProgress
            size={160}
            width={16}
            // fill={calcFill(data.avg_speed, maxValues.speed)}
            fill={45}
            tintColor={getColor("speed", data.avg_speed)}
            backgroundColor="#eee"
          />
        </TouchableOpacity>

        <TouchableOpacity
          activeOpacity={0.8}
          style={styles.innerCircle}
          onPress={() => setSelectedMetric(selectedMetric == "throttle" ? null:"throttle")}
        >
          <AnimatedCircularProgress
            size={120}
            width={12}
            // fill={calcFill(data.throttle_mean, maxValues.throttle)}
            fill={45}
            tintColor={getColor("throttle", data.throttle_mean)}
            backgroundColor="#eee"
          />
        </TouchableOpacity>

        <TouchableOpacity
          activeOpacity={0.8}
          style={styles.innerCircle}
          onPress={() => setSelectedMetric(selectedMetric == "coolant" ? null:"coolant")}
        >
          <AnimatedCircularProgress
            size={80}
            width={10}
            // fill={calcFill(data.coolant_temp, maxValues.coolant)}
            fill={45}
            tintColor={getColor("coolant", data.coolant_temp)}
            backgroundColor="#eee"
          />
        </TouchableOpacity>

        {/* ---- Tooltip ---- */}
        {selectedMetric && (
          <View style={styles.tooltip}>
            <Text style={styles.tooltipText}>
              {selectedMetric.toUpperCase()}:{" "}
              {data[
                selectedMetric === "rpm"
                  ? "avg_rpm"
                  : selectedMetric === "speed"
                  ? "avg_speed"
                  : selectedMetric === "throttle"
                  ? "throttle_mean"
                  : "coolant_temp"
              ]?.toFixed(2) ?? "--"}
            </Text>
          </View>
        )}
      </View>

            <View style={styles.legends}>
                <Text style={[styles.legendText, { color: getColor("rpm", data.avg_rpm) }]}>
                🔴 RPM: {data.avg_rpm?.toFixed(0) ?? "--"}
                </Text>
                <Text style={[styles.legendText, { color: getColor("speed", data.avg_speed) }]}>
                🔵 Speed: {data.avg_speed?.toFixed(0) ?? "--"} km/h
                </Text>
                <Text style={[styles.legendText, { color: getColor("throttle", data.throttle_mean) }]}>
                🟠 Throttle: {data.throttle_mean?.toFixed(0) ?? "--"} %
                </Text>
                <Text style={[styles.legendText, { color: getColor("coolant", data.coolant_temp) }]}>
                🧊 Coolant: {data.coolant_temp?.toFixed(0) ?? "--"} °C
                </Text>
            </View>
      </View>
      

      {/* ---- Bottom Info ---- */}
      <View style={styles.bottomInfo}>
        <Text style={styles.infoText}>
          Fuel Efficiency: {data.fuel_efficieny?.toFixed(2) ?? "--"} km/l
        </Text>
        <Text style={styles.infoText}>
          Anomalies: {data.anomalies ?? "--"}
        </Text>
      </View>
    </ScrollView>
  );
}
const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#f4f6f8", padding: 16 },
  title: {
    fontSize: 24,
    fontWeight: "700",
    marginBottom: 20,
    textAlign: "center",
  },
  circleRow: {
  flexDirection: "row",
  alignItems: "center",
  justifyContent: "space-between",
  marginVertical: 20,
  },
  circleStack: {
    alignItems: "center",
    justifyContent: "center",
    height: 260, // Enough room for all concentric circles
    position: "relative",
    flex: 1,
  },
  innerCircle: {
    position: "absolute",
  },
  tooltip: {
    position: "absolute",
    bottom: -30,
    backgroundColor: "#333",
    paddingVertical: 6,
    paddingHorizontal: 10,
    borderRadius: 6,
    elevation: 5,
  },
  tooltipText: {
    color: "white",
    fontSize: 13,
  },
  bottomInfo: {
    marginTop: 40,
    alignItems: "center",
  },
  infoText: {
    fontSize: 16,
    color: "#333",
    marginVertical: 4,
  },
});

export default TelemetryDashboard
