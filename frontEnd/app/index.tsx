import { Text, View, StyleSheet, FlatList } from "react-native";
import { ReactNode, useEffect, useState } from "react";
import { SafeAreaView } from "react-native-safe-area-context";
import TelemetryDashboard from "../components/TelemetryDashboard.js"
import io, { Socket } from 'socket.io-client'

const SERVER_URL = 'http://192.168.31.40:5000';

export default function HomeScreen(): ReactNode {
  
  interface Message {
    data : string;
  }

  const [socket, setSocket] = useState<Socket | null>(null);
  const [message, setMessage] = useState<Message[]>([])
  
  useEffect(() => {
    const s = io(SERVER_URL, {
      transports: ['websocket'],
      reconnection: true,
      reconnectionAttempts: 5,
      timeout: 10000,
    });

    // listen for connection events
    s.on('connect', () => {
      console.log('Connected to vapp server', s.id);
      s.emit('client_event', {data: 'RN client connected'});
    });

    s.on('server_message', (msg) => {
      console.log('Received: ', msg);
      setMessage((prev) => [...prev, msg]);
    });

    s.on('disconnect', () => {
      console.log('Disconnected from server');
    })

    setSocket(s);

    return () => {
      s.disconnect();
    };
  }, []);

  return (
    <SafeAreaView style={{flex: 1}}>
      <TelemetryDashboard/>
      <FlatList
        data={message}
        keyExtractor={(_, i) => i.toString()}
        renderItem={({item}) => <Text>{item.data}</Text>}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, justifyContent: 'center', alignItems: 'center'},
  text: {fontSize: 20, fontWeight: 'bold'},
})

