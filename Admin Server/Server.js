const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
dotenv.config();

const Routes = require('./routes/routes');
// const authRoutes = require('./routes/authRoutes');
// const authMiddleware = require('./middleware/auth');

const app = express();
app.use(cors());
app.use(express.json());

// Auth routes
app.use('/sensor', Routes);

// Protected murgi routes
// app.use('/names', authMiddleware, murgiRoutes);

app.get('/', (req, res) => {
  res.json("From Backend Side");
});

const PORT = process.env.PORT || 8000;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));