exports.getProfile = async (req, res) => {
  try {
    const user = req.user;
    if (user) {
      res.json({
        _id: user._id,
        name: user.name,
        email: user.email,
        profilePic: user.profilePic,
        skills: user.skills || [],
        languages: user.languages || [],
        education: user.education,
        github: user.github,
        linkedin: user.linkedin,
      });
    } else {
      res.status(404).json({ message: 'User not found' });
    }
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

exports.updateSkills = async (req, res) => {
  try {
    const { skills } = req.body;
    const user = await User.findByIdAndUpdate(
      req.user._id,
      { $set: { skills } },
      { new: true }
    );
    res.status(200).json({ skills: user.skills });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

exports.updateLanguages = async (req, res) => {
  try {
    const { languages } = req.body;
    const user = await User.findByIdAndUpdate(
      req.user._id,
      { $set: { languages } },
      { new: true }
    );
    res.status(200).json({ languages: user.languages });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

const axios = require('axios');
const FormData = require('form-data');
const { S3Client, GetObjectCommand } = require('@aws-sdk/client-s3');
const Resume = require('../models/Resume');
const User = require('../models/User');

const s3Config = new S3Client({
  region: process.env.AWS_REGION,
  credentials: {
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY,
  },
});

exports.extractResumeData = async (req, res) => {
  try {
    // Find the default resume for the user
    const defaultResume = await Resume.findOne({ userId: req.user._id, isDefault: true });
    
    if (!defaultResume) {
      return res.status(404).json({ message: 'No default resume found. Please upload and set a default resume first.' });
    }

    // 1. Fetch the file from S3 using S3Client
    let s3Key = null;
    try {
      const urlObj = new URL(defaultResume.resumeUrl);
      s3Key = decodeURIComponent(urlObj.pathname.substring(1));
    } catch (e) {
      return res.status(400).json({ message: 'Invalid resume URL format.' });
    }

    const getObjectParams = {
      Bucket: process.env.AWS_S3_BUCKET_NAME,
      Key: s3Key,
    };

    const s3Response = await s3Config.send(new GetObjectCommand(getObjectParams));
    
    // Helper to convert stream to buffer
    const streamToBuffer = (stream) =>
      new Promise((resolve, reject) => {
        const chunks = [];
        stream.on("data", (chunk) => chunks.push(chunk));
        stream.on("error", (err) => {
          console.error("Stream error:", err);
          reject(err);
        });
        stream.on("end", () => resolve(Buffer.concat(chunks)));
      });

    const buffer = await streamToBuffer(s3Response.Body);

    // 2. Prepare FormData for ATS module
    const form = new FormData();
    form.append('file', buffer, { filename: defaultResume.fileName });

    // 3. Call ATS module
    console.log('Calling ATS module at:', process.env.ATS_MODULE_URL);
    const atsResponse = await axios.post(process.env.ATS_MODULE_URL, form, {
      headers: {
        ...form.getHeaders(),
      },
    });

    const { matched_skills, missing_skills } = atsResponse.data;
    const allExtractedSkills = [...new Set([...matched_skills, ...missing_skills])];

    // Simple categorization for "Programming Languages" vs "Skills"
    // This is a basic heuristic. Ideally, the ATS module would categorize them.
    const commonLanguages = ['javascript', 'python', 'java', 'c++', 'c#', 'php', 'ruby', 'go', 'swift', 'kotlin', 'typescript', 'rust', 'sql', 'html', 'css'];
    
    const extractedLanguages = [];
    const extractedSkills = [];

    allExtractedSkills.forEach(skill => {
      if (commonLanguages.includes(skill.toLowerCase())) {
        extractedLanguages.push(skill);
      } else {
        extractedSkills.push(skill);
      }
    });

    // Update user profile with extracted data (add to existing without duplicates)
    const user = await User.findById(req.user._id);
    
    const updatedSkills = [...new Set([...(user.skills || []), ...extractedSkills])];
    const updatedLanguages = [...new Set([...(user.languages || []), ...extractedLanguages])];

    user.skills = updatedSkills;
    user.languages = updatedLanguages;
    
    await user.save();

    res.status(200).json({
      message: 'Skills extracted and profile updated successfully.',
      skills: user.skills,
      languages: user.languages,
      extractedCount: allExtractedSkills.length
    });

  } catch (error) {
    console.error('Error extracting skills:', error.message);
    if (error.code === 'ECONNREFUSED') {
      return res.status(503).json({ message: 'ATS module is not running. Please start the Python ATS service.' });
    }
    res.status(500).json({ message: error.message });
  }
};

exports.analyzeResume = async (req, res) => {
  try {
    // In a real application, you would parse the resume file (req.file)
    // and use an NLP service or AI model to analyze it.
    // For this implementation, we'll return a mock response matching the user's requirements.

    const mockResponse = {
      score: 78,
      skills: ["React", "Node.js", "JavaScript", "HTML", "CSS", "Express", "MongoDB"],
      missing_skills: ["Docker", "AWS", "TypeScript", "Redux", "GraphQL"],
      keywords_matched: 12,
      keywords_missing: 5,
      sections: {
        education: true,
        experience: true,
        projects: false,
        skills: true
      },
      suggestions: [
        "Add projects section to showcase your practical skills.",
        "Use more action verbs like 'Developed', 'Optimized', 'Managed'.",
        "Include relevant keywords like AWS or Docker to improve ATS matching.",
        "Add more measurable achievements with percentages or numbers."
      ]
    };

    // Simulate some processing delay
    setTimeout(() => {
      res.status(200).json(mockResponse);
    }, 2000);

  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};
