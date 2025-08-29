const express = require('express');
const router = express.Router();
const AdminController = require('../controllers/AdminController');

router.get('/', AdminController.getAll);
router.post('/insert', AdminController.insertData);

module.exports = router;