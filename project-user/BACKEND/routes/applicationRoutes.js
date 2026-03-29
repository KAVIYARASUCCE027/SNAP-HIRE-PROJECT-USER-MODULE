const express = require('express');
const router = express.Router();
const { applyForJob } = require('../controllers/applicationController');
const { protect } = require('../middleware/authMiddleware');

router.post('/apply', protect, applyForJob);

module.exports = router;
