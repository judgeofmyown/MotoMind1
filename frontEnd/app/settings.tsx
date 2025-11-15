import { View, Text, StyleSheet } from "react-native";
import { ReactNode } from "react";


export default function SettingScreen(): ReactNode {
    return (
        <View style={styles.container}>
            <Text style={styles.text}>Settings Page</Text>
        </View>
    )
}

const styles = StyleSheet.create({
    container: {flex: 1, justifyContent: "center", alignItems: "center"},
    text: {fontSize: 20, fontWeight: "bold"},
});
