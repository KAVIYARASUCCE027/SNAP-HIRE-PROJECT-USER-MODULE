const express = require('express');
const router = express.Router();
const passport = require('passport');
const {
  signup,
  login,
  forgotPassword,
  verifyOTP,
  resetPassword,
  googleCallback
} = require('../controllers/authController');

router.post('/signup', signup);
router.post('/login', login);
router.post('/forgot-password', (req, res, next) => {
  console.log("🔥 Forgot password route hit");
  next();
}, forgotPassword);
router.post('/verify-otp', verifyOTP);
router.post('/reset-password', resetPassword);

// Google OAuth
router.get('/google', passport.authenticate('google', { scope: ['profile', 'email'] }));
router.get(
  '/google/callback',
  passport.authenticate('google', { failureRedirect: 'http://localhost:5173/login' }),
  googleCallback
);

module.exports = router;
