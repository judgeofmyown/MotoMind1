import { View, Text, StyleSheet } from "react-native";
import { ReactNode } from "react";

export default function ProfileSection(): ReactNode {
    return (
        <View style={style.container}>
            <Text style={style.text}>Profile page</Text>
        </View>
    )
}

const style = StyleSheet.create({
    container: { flex: 1, justifyContent: "center", alignItems: "center" },
    text: { fontSize: 20, fontWeight: "bold" },
})
