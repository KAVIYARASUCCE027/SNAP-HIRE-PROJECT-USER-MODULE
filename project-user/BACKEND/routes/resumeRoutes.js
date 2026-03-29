const express = require('express');
const router = express.Router();
const { uploadResumeMiddleware, uploadResume, getResumes, setDefaultResume, deleteResume } = require('../controllers/resumeController');
const { protect } = require('../middleware/authMiddleware');

router.post('/upload', protect, uploadResumeMiddleware, uploadResume);
router.get('/', protect, getResumes);
router.patch('/:resumeId/default', protect, setDefaultResume);
router.delete('/:resumeId', protect, deleteResume);

module.exports = router;
