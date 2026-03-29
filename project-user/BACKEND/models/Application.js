const mongoose = require('mongoose');

const ApplicationSchema = new mongoose.Schema(
  {
    userId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    jobId: { type: String, required: true },
    resumeUrl: { type: String, required: true },
  },
  { timestamps: true }
);

module.exports = mongoose.model('Application', ApplicationSchema);
