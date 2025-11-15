import React from "react";
import { StyleSheet, View, Text, Dimensions } from "react-native";
import Animated, { useSharedValue, useAnimatedStyle, withSpring } from "react-native-reanimated";
import { Gesture, GestureDetector  } from "react-native-gesture-handler";

const { height } = Dimensions.get("window");

const CLOSED = height - 75;
const OPEN = 90;

export default function LogWindow() {
    const translateY = useSharedValue(CLOSED);
    const contextY = useSharedValue(0);

    // Gesture
    const pan = Gesture.Pan()
        .onStart(() => {
        contextY.value = translateY.value;
        })
        .onUpdate((event) => {
        const newPos = contextY.value + event.translationY;
        translateY.value = Math.max(OPEN, Math.min(newPos, CLOSED));
        })
        .onEnd((event) => {
        const shouldOpen = translateY.value < height / 1.5 || event.velocityY < -500;

        translateY.value = shouldOpen
            ? withSpring(OPEN, { damping: 100 })
            : withSpring(CLOSED, { damping: 100 });
        });

    const sheetStyle = useAnimatedStyle(() => ({
        transform: [{ translateY: translateY.value }],
    }));

    return (
        <GestureDetector gesture={pan}>
        <Animated.View style={[styles.sheet, sheetStyle]}>
            <View style={styles.handle}/>
            <Text style={styles.text}>Bottom Sheet Content</Text>
        </Animated.View>
        </GestureDetector>
    );
}

const styles = StyleSheet.create({
  sheet: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    height: height,
    backgroundColor: "#fff",
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    elevation: 10,
    paddingTop: 10,
  },
  handle: {
    width: 60,
    height: 6,
    backgroundColor: "#ccc",
    alignSelf: "center",
    borderRadius: 3,
    marginBottom: 10,
  },
  content: {
    padding: 20,
    fontSize: 18,
  },
});