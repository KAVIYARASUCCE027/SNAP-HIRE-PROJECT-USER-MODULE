require('dotenv').config();
const nodemailer = require('nodemailer');

async function testEmail() {
  console.log('Testing with User:', process.env.EMAIL_USER);
  const transporter = nodemailer.createTransport({
    service: 'gmail',
    auth: {
      user: process.env.EMAIL_USER,
      pass: process.env.EMAIL_PASS,
    },
  });

  try {
    await transporter.verify();
    console.log('✅ SMTP connection is verified successfully!');
  } catch (error) {
    console.error('❌ SMTP verification failed:', error);
  }
}

testEmail();
