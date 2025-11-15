import { Tabs } from "expo-router";
import {Ionicons} from '@expo/vector-icons'
import { StatusBar } from "expo-status-bar";
import { GestureHandlerRootView } from "react-native-gesture-handler";


export default function RootLayout() {
  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
    <StatusBar style="dark"/>
    <Tabs screenOptions={{ headerShown: false,
      tabBarActiveTintColor: "tomato",
      tabBarInactiveTintColor: "gray",
    }}>
      <Tabs.Screen
        name="index"
        options={{
          title: "Home",
          tabBarIcon: ({color, size}: {color: string; size: number}) =>(
            <Ionicons name="home" size={size} color={color}/>
          )
        }}
      />
      <Tabs.Screen
        name="settings"
        options={{
          title: "Settings",
          tabBarIcon: ({color, size}: {color: string; size: number}) => (
            <Ionicons name="settings" size={size} color={color}/>
          )
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: "Profile",
          tabBarIcon: ({ color, size }: { color: string; size: number }) => (
            <Ionicons name="person" size={size} color={color} />
          ),
        }}
      />
    </Tabs>
    </GestureHandlerRootView>
    
  )
}
