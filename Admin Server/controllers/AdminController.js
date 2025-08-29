const admin = require('../model/AdminModel');

exports.getAll = (req, res) => {
  admin.getAll((err, data) => {
    if (err) return res.status(500).json(err);
    res.json(data);
  });
};

// exports.create = (req, res) => {
//   const { Name, AGE } = req.body;
//   if (!Name || !AGE) return res.status(400).json({ error: "Name and AGE are required" });

//   Murgi.create({ Name, AGE }, (err, newItem) => {
//     if (err) return res.status(500).json(err);
//     res.json(newItem);
//   });
// };

// exports.delete = (req, res) => {
//   const { id } = req.params;
//   Murgi.delete(id, (err) => {
//     if (err) return res.status(500).json(err);
//     res.json({ message: "Deleted successfully" });
//   });
// };

// exports.update = (req, res) => {
//   const { id } = req.params;
//   const { Name, AGE } = req.body;
//   if (!Name || !AGE) return res.status(400).json({ error: "Name and AGE are required" });

//   Murgi.update({ id, Name, AGE }, (err) => {
//     if (err) return res.status(500).json(err);
//     res.json({ ID: id, Name, AGE });
//   });
// };
// NEW: Insert Data
exports.insertData = (req, res) => {
  const { temp, light, topic } = req.body;

  admin.insertData(temp, light, topic, (err, result) => {
    if (err) return res.status(500).json(err);
    res.json({ message: "Data inserted successfully", id: result.insertId });
  });
};