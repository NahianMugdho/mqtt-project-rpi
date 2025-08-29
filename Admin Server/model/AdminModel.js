const db = require('../config/db');

const Admin = {
  getAll: (callback) => {
    db.query("SELECT * FROM `sensor_data`", callback);
  },

  insertData: (temp, light, topic, callback) => {
    db.query("INSERT INTO sensor_data (temp, humidity, light, topic, role) VALUES (?, NULL, ?, ?, 'admin')",[temp, light, topic], callback);
  }




};

module.exports = Admin;