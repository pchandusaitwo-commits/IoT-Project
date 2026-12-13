import { useEffect, useState } from "react";

export default function useNetwork() {

  const [data, setData] = useState({
    statistics: {},
    devices: [],
    packets: [],
    alerts: [],
    traffic_history: []
  });

  const [connected, setConnected] = useState(false);

  useEffect(() => {

    let socket;
    let reconnectTimer;
    let stopped = false;

    function connect() {

      socket = new WebSocket(
        "ws://127.0.0.1:8000/ws"
      );

      socket.onopen = () => {
        setConnected(true);
        console.log("WebSocket connected");
      };

      socket.onmessage = (event) => {

        try {
          const message = JSON.parse(event.data);

          if (message.type === "network_update") {
            setData(message);
          }

        } catch (error) {
          console.error(error);
        }
      };

      socket.onclose = () => {

        setConnected(false);

        if (!stopped) {
          reconnectTimer = setTimeout(connect, 3000);
        }
      };

      socket.onerror = () => {
        socket.close();
      };
    }

    connect();

    return () => {
      stopped = true;
      clearTimeout(reconnectTimer);
      socket?.close();
    };

  }, []);

  return { data, connected };
}