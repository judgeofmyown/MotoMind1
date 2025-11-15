import { Text, View, StyleSheet, FlatList } from "react-native";
import { ReactNode, useEffect, useState } from "react";
import { SafeAreaView } from "react-native-safe-area-context";
import TelemetryDashboard from "../components/TelemetryDashboard.js"
import io, { Socket } from 'socket.io-client'
import MessageWindow from "../components/MessageWindow.js"
import LogWindow from "../components/LogWindow.js"

const SERVER_URL = 'http://192.168.31.40:5000';
const DEBUG = true

export default function HomeScreen(): ReactNode {
  
  interface Message {
    data : string;
  }

  const [socket, setSocket] = useState<Socket | null>(null);
  const [message, setMessage] = useState<Message[]>([])
  
  useEffect(() => {
    if (DEBUG){
      setMessage([
      { data: "Sample log A" },
      { data: "Sample log B" },
      { data: "Sample log C" },
      { data: "Sample log C" },
      ])
    }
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
    <SafeAreaView style={{flex: 1, flexDirection: "column", justifyContent: "center"}}>
      <TelemetryDashboard/>
      <MessageWindow messages={message}/>
      <LogWindow/>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, justifyContent: 'center', alignItems: 'center'},
  text: {fontSize: 20, fontWeight: 'bold'},
})

