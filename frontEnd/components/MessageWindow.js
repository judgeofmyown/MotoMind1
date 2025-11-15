import { View, Text, StyleSheet, FlatList } from "react-native";

export default function MessageWindow({ messages }) {
    return (
        <View style={styles.container}>
            <Text style={styles.title}>Server</Text>

            <FlatList
                data={messages}
                keyExtractor={(_,i) => i.toString()}
                renderItem={({ item }) => <Text style={styles.log}>{item.data}</Text>}
                contentContainerStyle={{ padding: 8 }}
            />
        </View>
    )
}

const styles = StyleSheet.create({
    container: {
        height: 350,
        backgroundColor: "#111",
        marginHorizontal: 12,
        marginTop: 12,
        borderRadius: 10,
        padding: 8,
        borderWidth: 1,
        borderColor: "#333",
    },
    title: {
        color: "#0f0",
        fontWeight: "bold",
        marginBottom: 6,
    },
    log: {
        color: "#ddd",
        fontSize: 14,
        marginBottom: 4,
    },
})