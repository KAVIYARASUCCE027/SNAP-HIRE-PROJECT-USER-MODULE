const { S3Client, DeleteObjectCommand } = require('@aws-sdk/client-s3');
const multer = require('multer');
const multerS3 = require('multer-s3');
const Resume = require('../models/Resume');
require('dotenv').config();

// S3 Client Configuration
const s3Config = new S3Client({
  region: process.env.AWS_REGION,
  credentials: {
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY,
  },
});

const upload = multer({
  storage: multerS3({
    s3: s3Config,
    bucket: process.env.AWS_S3_BUCKET_NAME || 'test-bucket',
    metadata: function (req, file, cb) {
      cb(null, { fieldName: file.fieldname });
    },
    key: function (req, file, cb) {
      cb(null, `resumes/${req.user._id}/${Date.now().toString()}-${file.originalname}`);
    },
  }),
  limits: { fileSize: 5 * 1024 * 1024 }, // 5MB limit
  fileFilter: (req, file, cb) => {
    if (file.mimetype === 'application/pdf' || 
        file.mimetype === 'application/msword' || 
        file.mimetype === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') {
      cb(null, true);
    } else {
      cb(new Error('Only PDF, DOC, and DOCX formats are allowed!'), false);
    }
  }
});

exports.uploadResumeMiddleware = (req, res, next) => {
  const fileUpload = upload.single('resume');
  
  fileUpload(req, res, function (err) {
    console.log('--- File Upload Debug ---');
    console.log('Req.file:', req.file);
    console.log('Req.body:', req.body);
    
    if (err instanceof multer.MulterError) {
      console.error('Multer Error Object:', err);
      return res.status(400).json({ message: `Multer Error: ${err.message}`, error: err });
    } else if (err) {
      console.error('Unknown Upload Error:', err);
      return res.status(400).json({ message: `Upload Error: ${err.message}`, error: err });
    }
    
    // Everything went fine.
    next();
  });
};

exports.uploadResume = async (req, res) => {
  try {
    if (!req.file) {
      console.error('No req.file found! Likely a mismatch in form field name or Axios header boundary issue.');
      return res.status(400).json({ message: 'No file uploaded or invalid format.' });
    }

    console.log('File successfully uploaded to S3:', req.file.location);

    const newResume = new Resume({
      userId: req.user._id,
      resumeUrl: req.file.location, // S3 URL provided by multer-s3
      fileName: req.file.originalname,
    });

    // Check if this is the first resume
    const existingResumes = await Resume.countDocuments({ userId: req.user._id });
    if (existingResumes === 0) {
      newResume.isDefault = true;
    }

    await newResume.save();
    res.status(201).json(newResume);
  } catch (error) {
    console.error('Error uploading resume:', error);
    res.status(500).json({ message: 'Server error uploading resume.' });
  }
};

exports.getResumes = async (req, res) => {
  try {
    const resumes = await Resume.find({ userId: req.user._id }).sort({ createdAt: -1 });
    res.status(200).json(resumes);
  } catch (error) {
    res.status(500).json({ message: 'Error fetching resumes.' });
  }
};

exports.setDefaultResume = async (req, res) => {
  try {
    const { resumeId } = req.params;

    // Unset all existing defaults
    await Resume.updateMany({ userId: req.user._id }, { $set: { isDefault: false } });

    // Set the selected one as default
    const updatedResume = await Resume.findOneAndUpdate(
      { _id: resumeId, userId: req.user._id },
      { $set: { isDefault: true } },
      { new: true }
    );

    if (!updatedResume) {
      return res.status(404).json({ message: 'Resume not found.' });
    }

    res.status(200).json(updatedResume);
  } catch (error) {
    res.status(500).json({ message: 'Error setting default resume.' });
  }
};

exports.deleteResume = async (req, res) => {
  try {
    const { resumeId } = req.params;
    const resume = await Resume.findOne({ _id: resumeId, userId: req.user._id });

    if (!resume) {
      return res.status(404).json({ message: 'Resume not found.' });
    }

    // Better handling logic to extract S3 Key
    let s3Key = null;
    try {
        const urlObj = new URL(resume.resumeUrl);
        s3Key = decodeURIComponent(urlObj.pathname.substring(1));
    } catch(e) { 
        console.error('Error parsing S3 URL', e); 
    }

    if (s3Key) {
        const deleteParams = {
            Bucket: process.env.AWS_S3_BUCKET_NAME || 'test-bucket',
            Key: s3Key,
        };

        try {
            await s3Config.send(new DeleteObjectCommand(deleteParams));
        } catch (s3Error) {
            console.error('Failed to delete from S3, proceeding to delete DB record:', s3Error);
        }
    }

    await Resume.deleteOne({ _id: resumeId, userId: req.user._id });

    // If deleted resume was default, make the most recent one default
    if (resume.isDefault) {
      const nextResume = await Resume.findOne({ userId: req.user._id }).sort({ createdAt: -1 });
      if (nextResume) {
        nextResume.isDefault = true;
        await nextResume.save();
      }
    }

    res.status(200).json({ message: 'Resume deleted successfully.', deletedId: resumeId });
  } catch (error) {
    console.error('Error deleting resume:', error);
    res.status(500).json({ message: 'Error deleting resume.' });
  }
};
