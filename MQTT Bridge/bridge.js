const mqtt = require("mqtt");
const fs = require("fs");
const express = require("express");
const { Server } = require("socket.io");
const http = require("http");

const app = express();
const server = http.createServer(app);
const io = new Server(server, { cors: { origin: "*" } });

const options = {
  port: 8883,
  host: "localhost",
  protocol: "mqtts",
  username: "admin",
  password: "StrongPassword123",

  ca: fs.readFileSync("server.crt")
};

const client = mqtt.connect(options);

client.on("connect", () => {
  console.log("MQTT connected");
  client.subscribe(["virtualPi3/temp", "virtualPi3/light"]);
});

client.on("message", (topic, message) => {
  const data = message.toString();
  io.emit("mqtt_message", { topic, data });
});



// ---------------------------
// Socket.IO (Frontend bridge)
// ---------------------------
io.on("connection", (socket) => {
  console.log("⚡ Frontend connected");

  // When frontend sends LED toggle command
  socket.on("toggle_led", (value) => {
    console.log("⬆️ Publishing to control/ultraX:", value);
    client.publish("control/ultraX", value.toString(), { qos: 1 });
  });

  socket.on("disconnect", () => {
    console.log("❌ Frontend disconnected");
  });
});




server.listen(4000, () => console.log("Bridge running on http://localhost:4000"));
