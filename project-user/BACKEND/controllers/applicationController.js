const Application = require('../models/Application');

exports.applyForJob = async (req, res) => {
  try {
    const { jobId, resumeUrl } = req.body;

    if (!jobId || !resumeUrl) {
      return res.status(400).json({ message: 'Job ID and Resume URL are required.' });
    }

    const newApplication = new Application({
      userId: req.user._id,
      jobId,
      resumeUrl,
    });

    await newApplication.save();

    res.status(201).json({ message: 'Applied successfully', application: newApplication });
  } catch (error) {
    console.error('Error applying for job:', error);
    res.status(500).json({ message: 'Server error applying for job.' });
  }
};
