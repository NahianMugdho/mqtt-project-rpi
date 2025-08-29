import React, { useEffect, useState } from "react";
import socket from "../../socket";
import axios from "axios";

const Mqtt = () => {
  const [data, setData] = useState({});
  const [ledState, setLedState] = useState(false); // separate state for LED

  useEffect(() => {
    const handler = (msg) => {
      setData((prev) => {
        const updated = { ...prev, [msg.topic]: msg.data };

        // Send data to server if both temp & light are available
        if (updated["virtualPi3/temp"] && updated["virtualPi3/light"]) {
          axios.post("http://localhost:8000/sensor/insert", {
            temp: updated["virtualPi3/temp"],
            light: updated["virtualPi3/light"],
            topic: "virtualPi3",
          })
          .then((res) => console.log("Data saved:", res.data))
          .catch((err) => console.error("Error saving data:", err));
        }

        return updated;
      });
    };

    socket.on("mqtt_message", handler);
    return () => socket.off("mqtt_message", handler);
  }, []);

  const toggleLed = (value) => {
    socket.emit("toggle_led", value);
    setLedState(value === 1); // immediately update UI
  };

  return (
    <div>
      <h2>Raspberry Pi Data</h2>
      <p>🌡 Temp: {data["virtualPi3/temp"] || "N/A"}</p>
      <p>💡 Light: {data["virtualPi3/light"] || "N/A"}</p>

      <h3>LED Control</h3>
      <button
        onClick={() => toggleLed(1)}
        disabled={ledState} // disable if already ON
      >
        Turn ON
      </button>
      <button
        onClick={() => toggleLed(0)}
        disabled={!ledState} // disable if already OFF
      >
        Turn OFF
      </button>
      <p>LED is currently: {ledState ? "ON" : "OFF"}</p>
    </div>
  );
};

export default Mqtt;
