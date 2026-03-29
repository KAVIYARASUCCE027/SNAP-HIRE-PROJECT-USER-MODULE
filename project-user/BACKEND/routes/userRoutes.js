const express = require('express');
const router = express.Router();
const multer = require('multer');
const { getProfile, analyzeResume, updateSkills, updateLanguages, extractResumeData } = require('../controllers/userController');
const { protect } = require('../middleware/authMiddleware');

// Multer setup for file uploads
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, 'uploads/');
  },
  filename: function (req, file, cb) {
    cb(null, Date.now() + '-' + file.originalname);
  }
});
const upload = multer({ storage: storage });

router.get('/profile', protect, getProfile);
router.put('/skills', protect, updateSkills);
router.put('/languages', protect, updateLanguages);
router.post('/extract-resume-data', protect, extractResumeData);
router.post('/analyze-resume', protect, upload.single('resume'), analyzeResume);

module.exports = router;
