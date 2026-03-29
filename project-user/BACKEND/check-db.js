require('dotenv').config();
const mongoose = require('mongoose');
const User = require('./models/User');

async function checkUsers() {
  try {
    await mongoose.connect(process.env.MONGO_URI);
    console.log('✅ Connected to MongoDB');
    
    const count = await User.countDocuments();
    console.log(`Total users: ${count}`);
    
    const users = await User.find({}, 'name email').limit(5);
    console.log('Sample users:', users);
    
    await mongoose.connection.close();
  } catch (error) {
    console.error('❌ MongoDB check failed:', error);
  }
}

checkUsers();
