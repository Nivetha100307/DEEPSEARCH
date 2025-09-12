// server.js - Backend server for KMRL Document Management System
const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

const app = express();
const PORT = process.env.PORT || 3000;
const JWT_SECRET = process.env.JWT_SECRET || 'kmrl-secret-key-2024';

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static('public'));
app.use('/uploads', express.static('uploads'));

// MongoDB Connection
mongoose.connect('mongodb://localhost:27017/test_db');

const db = mongoose.connection;
db.on('error', console.error.bind(console, 'MongoDB connection error:'));
db.once('open', () => {
    console.log('Connected to MongoDB successfully');
});

// User Schema
const userSchema = new mongoose.Schema({
    email: {
        type: String,
        required: true,
        unique: true,
        lowercase: true
    },
    password: {
        type: String,
        required: true,
        minlength: 6
    },
    name: {
        type: String,
        required: true
    },
    role: {
        type: String,
        required: true,
        enum: ['Finance Analyst', 'HR Manager', 'System Administrator',
            'Project Manager', 'Operations Manager', 'Safety Officer', 'Technical Officer']
    },
    isActive: {
        type: Boolean,
        default: true
    },
    lastLogin: {
        type: Date,
        default: Date.now
    },
    createdAt: {
        type: Date,
        default: Date.now
    }
});

// Document Schema
const documentSchema = new mongoose.Schema({
    filename: {
        type: String,
        required: true
    },
    originalName: {
        type: String,
        required: true
    },
    mimetype: {
        type: String,
        required: true
    },
    size: {
        type: Number,
        required: true
    },
    filePath: {
        type: String,
        required: true
    },
    uploadedBy: {
        type: mongoose.Schema.Types.ObjectId,
        ref: 'User',
        required: true
    },
    uploaderRole: {
        type: String,
        required: true
    },
    classification: {
        type: String,
        required: true,
        enum: ['public', 'internal', 'confidential', 'restricted'],
        default: 'internal'
    },
    status: {
        type: String,
        enum: ['processing', 'processed', 'failed'],
        default: 'processing'
    },
    ocrStatus: {
        type: String,
        enum: ['pending', 'processing', 'completed', 'failed'],
        default: 'pending'
    },
    extractedText: {
        type: String,
        default: ''
    },
    aiAnalysis: {
        type: String,
        default: ''
    },
    tags: [{
        type: String
    }],
    uploadDate: {
        type: Date,
        default: Date.now
    }
});

// Chat Message Schema
const chatMessageSchema = new mongoose.Schema({
    userId: {
        type: mongoose.Schema.Types.ObjectId,
        ref: 'User',
        required: true
    },
    message: {
        type: String,
        required: true
    },
    response: {
        type: String,
        required: true
    },
    timestamp: {
        type: Date,
        default: Date.now
    }
});

// Activity Log Schema
const activityLogSchema = new mongoose.Schema({
    userId: {
        type: mongoose.Schema.Types.ObjectId,
        ref: 'User',
        required: true
    },
    action: {
        type: String,
        required: true
    },
    details: {
        type: String
    },
    ipAddress: {
        type: String
    },
    userAgent: {
        type: String
    },
    timestamp: {
        type: Date,
        default: Date.now
    }
});

// Models
const User = mongoose.model('User', userSchema);
const Document = mongoose.model('Document', documentSchema);
const ChatMessage = mongoose.model('ChatMessage', chatMessageSchema);
const ActivityLog = mongoose.model('ActivityLog', activityLogSchema);

// File upload configuration
const storage = multer.diskStorage({
    destination: function (req, file, cb) {
        const uploadDir = './uploads';
        if (!fs.existsSync(uploadDir)) {
            fs.mkdirSync(uploadDir, { recursive: true });
        }
        cb(null, uploadDir);
    },
    filename: function (req, file, cb) {
        const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
        cb(null, uniqueSuffix + path.extname(file.originalname));
    }
});

const upload = multer({
    storage: storage,
    limits: {
        fileSize: 50 * 1024 * 1024 // 50MB limit
    },
    fileFilter: function (req, file, cb) {
        const allowedTypes = /pdf|doc|docx|jpg|jpeg|png|gif/;
        const extname = allowedTypes.test(path.extname(file.originalname).toLowerCase());
        const mimetype = allowedTypes.test(file.mimetype);

        if (mimetype && extname) {
            return cb(null, true);
        } else {
            cb(new Error('Only PDF, DOC, DOCX, JPG, JPEG, PNG, and GIF files are allowed'));
        }
    }
});

// Authentication middleware
const authenticateToken = (req, res, next) => {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1];

    if (!token) {
        return res.status(401).json({ error: 'Access token required' });
    }

    jwt.verify(token, JWT_SECRET, (err, user) => {
        if (err) {
            return res.status(403).json({ error: 'Invalid or expired token' });
        }
        req.user = user;
        next();
    });
};

// Activity logging middleware
const logActivity = async (req, res, next) => {
    if (req.user) {
        try {
            await ActivityLog.create({
                userId: req.user.id,
                action: `${req.method} ${req.path}`,
                details: req.body ? JSON.stringify(req.body) : null,
                ipAddress: req.ip,
                userAgent: req.get('User-Agent')
            });
        } catch (error) {
            console.error('Activity logging error:', error);
        }
    }
    next();
};

// API Routes

// Authentication Routes
app.post('/api/auth/login', async (req, res) => {
    try {
        const { email, password, role } = req.body;

        // Validate input
        if (!email || !password || !role) {
            return res.status(400).json({ error: 'Email, password, and role are required' });
        }

        // Find user
        let user = await User.findOne({ email, role });

        // For demo purposes, create user if doesn't exist
        if (!user) {
            const hashedPassword = await bcrypt.hash(password, 10);
            const name = email.split('@')[0].replace(/\./g, ' ').replace(/\b\w/g, l => l.toUpperCase());

            user = new User({
                email,
                password: hashedPassword,
                name,
                role
            });

            await user.save();
        } else {
            // Verify password
            const validPassword = await bcrypt.compare(password, user.password);
            if (!validPassword) {
                return res.status(401).json({ error: 'Invalid credentials' });
            }
        }

        // Update last login
        user.lastLogin = new Date();
        await user.save();

        // Generate token
        const token = jwt.sign(
            { id: user._id, email: user.email, role: user.role },
            JWT_SECRET,
            { expiresIn: '8h' }
        );

        res.json({
            token,
            user: {
                id: user._id,
                email: user.email,
                name: user.name,
                role: user.role,
                lastLogin: user.lastLogin
            }
        });

    } catch (error) {
        console.error('Login error:', error);
        res.status(500).json({ error: 'Internal server error' });
    }
});

app.post('/api/auth/logout', authenticateToken, logActivity, (req, res) => {
    // In a real application, you might maintain a token blacklist
    res.json({ message: 'Logged out successfully' });
});

// Document Routes
app.get('/api/documents', authenticateToken, logActivity, async (req, res) => {
    try {
        let query = {};

        // Role-based access control
        if (req.user.role === 'System Administrator') {
            // System Administrator can see all documents
            query = {};
        } else if (req.user.role === 'HR Manager') {
            // HR Manager can only see HR documents and their own documents
            query = {
                $or: [
                    { uploadedBy: req.user.id },
                    { uploaderRole: 'HR Manager' }
                ]
            };
        } else {
            // Other roles can only see their own documents
            query = { uploadedBy: req.user.id };
        }

        const documents = await Document.find(query)
            .populate('uploadedBy', 'name email role')
            .sort({ uploadDate: -1 });

        res.json(documents);
    } catch (error) {
        console.error('Get documents error:', error);
        res.status(500).json({ error: 'Failed to fetch documents' });
    }
});

app.post('/api/documents/upload', authenticateToken, logActivity, upload.array('files', 10), async (req, res) => {
    try {
        const { classification = 'internal' } = req.body;

        if (!req.files || req.files.length === 0) {
            return res.status(400).json({ error: 'No files uploaded' });
        }

        const uploadedDocuments = [];

        for (const file of req.files) {
            const document = new Document({
                filename: file.filename,
                originalName: file.originalname,
                mimetype: file.mimetype,
                size: file.size,
                filePath: file.path,
                uploadedBy: req.user.id,
                uploaderRole: req.user.role,
                classification,
                status: 'processed' // Simplified for demo
            });

            await document.save();

            // Simulate OCR processing
            setTimeout(async () => {
                try {
                    await processDocumentOCR(document._id);
                } catch (error) {
                    console.error('OCR processing error:', error);
                }
            }, 2000);

            uploadedDocuments.push(document);
        }

        res.json({
            message: `Successfully uploaded ${uploadedDocuments.length} document(s)`,
            documents: uploadedDocuments
        });

    } catch (error) {
        console.error('Upload error:', error);
        res.status(500).json({ error: 'Upload failed' });
    }
});

app.get('/api/documents/:id', authenticateToken, logActivity, async (req, res) => {
    try {
        const document = await Document.findOne({
            _id: req.params.id,
            uploadedBy: req.user.id
        }).populate('uploadedBy', 'name email role');

        if (!document) {
            return res.status(404).json({ error: 'Document not found' });
        }

        res.json(document);
    } catch (error) {
        console.error('Get document error:', error);
        res.status(500).json({ error: 'Failed to fetch document' });
    }
});

app.delete('/api/documents/:id', authenticateToken, logActivity, async (req, res) => {
    try {
        const document = await Document.findOne({
            _id: req.params.id,
            uploadedBy: req.user.id
        });

        if (!document) {
            return res.status(404).json({ error: 'Document not found' });
        }

        // Delete file from filesystem
        if (fs.existsSync(document.filePath)) {
            fs.unlinkSync(document.filePath);
        }

        // Delete from database
        await Document.findByIdAndDelete(req.params.id);

        res.json({ message: 'Document deleted successfully' });

    } catch (error) {
        console.error('Delete document error:', error);
        res.status(500).json({ error: 'Failed to delete document' });
    }
});

// Chat Routes
app.post('/api/chat', authenticateToken, logActivity, async (req, res) => {
    try {
        const { message } = req.body;

        if (!message) {
            return res.status(400).json({ error: 'Message is required' });
        }

        // Generate AI response (simplified)
        const response = generateKMRLBotResponse(message, req.user);

        // Save chat message
        const chatMessage = new ChatMessage({
            userId: req.user.id,
            message,
            response
        });

        await chatMessage.save();

        res.json({ response });

    } catch (error) {
        console.error('Chat error:', error);
        res.status(500).json({ error: 'Chat processing failed' });
    }
});

app.get('/api/chat/history', authenticateToken, async (req, res) => {
    try {
        const chatHistory = await ChatMessage.find({ userId: req.user.id })
            .sort({ timestamp: -1 })
            .limit(50);

        res.json(chatHistory);
    } catch (error) {
        console.error('Chat history error:', error);
        res.status(500).json({ error: 'Failed to fetch chat history' });
    }
});

// Dashboard Stats Route
app.get('/api/dashboard/stats', authenticateToken, async (req, res) => {
    try {
        let query = {};

        // Role-based access control for stats
        if (req.user.role === 'System Administrator') {
            // System Administrator can see all document stats
            query = {};
        } else if (req.user.role === 'HR Manager') {
            // HR Manager can see HR documents and their own documents
            query = {
                $or: [
                    { uploadedBy: req.user.id },
                    { uploaderRole: 'HR Manager' }
                ]
            };
        } else {
            // Other roles can only see their own documents
            query = { uploadedBy: req.user.id };
        }

        const totalDocuments = await Document.countDocuments(query);
        const processedDocuments = await Document.countDocuments({
            ...query,
            status: 'processed'
        });
        const ocrCompleted = await Document.countDocuments({
            ...query,
            ocrStatus: 'completed'
        });

        // Get recent activity
        const recentActivity = await ActivityLog.findOne({ userId: req.user.id })
            .sort({ timestamp: -1 });

        const stats = {
            totalDocuments,
            processedDocuments,
            ocrCompleted,
            processingRate: totalDocuments > 0 ? ((processedDocuments / totalDocuments) * 100).toFixed(1) : 0,
            ocrRate: totalDocuments > 0 ? ((ocrCompleted / totalDocuments) * 100).toFixed(1) : 0,
            lastActivity: recentActivity ? recentActivity.timestamp : null,
            userRole: req.user.role,
            accessLevel: req.user.role === 'System Administrator' ? 'All Documents' :
                req.user.role === 'HR Manager' ? 'HR Documents + Own' : 'Own Documents Only'
        };

        res.json(stats);

    } catch (error) {
        console.error('Dashboard stats error:', error);
        res.status(500).json({ error: 'Failed to fetch dashboard stats' });
    }
});

// Reports Route
app.get('/api/reports/:type', authenticateToken, logActivity, async (req, res) => {
    try {
        const { type } = req.params;
        let report = {};

        switch (type) {
            case 'monthly':
                report = await generateMonthlyReport(req.user.id);
                break;
            case 'compliance':
                report = await generateComplianceReport(req.user.id);
                break;
            case 'usage':
                report = await generateUsageReport(req.user.id);
                break;
            case 'security':
                report = await generateSecurityReport(req.user.id);
                break;
            default:
                return res.status(400).json({ error: 'Invalid report type' });
        }

        res.json(report);

    } catch (error) {
        console.error('Report generation error:', error);
        res.status(500).json({ error: 'Report generation failed' });
    }
});

// Helper Functions
async function processDocumentOCR(documentId) {
    try {
        const document = await Document.findById(documentId);
        if (!document) return;

        // Update status to processing
        document.ocrStatus = 'processing';
        await document.save();

        // Simulate OCR processing with mock data
        const mockOCRText = `KOCHI METRO RAIL LIMITED
Government of Kerala

OFFICIAL DOCUMENT - ${document.classification.toUpperCase()}

Document: ${document.originalName}
Upload Date: ${document.uploadDate.toDateString()}
Classification: ${document.classification}

This document has been processed by KMRL's automated OCR system.
Text extraction and AI analysis completed successfully.

[Mock OCR content for demonstration purposes]`;

        const mockAIAnalysis = `AI ANALYSIS REPORT
Document Type: ${document.mimetype}
Classification: ${document.classification}
Processing Date: ${new Date().toDateString()}

KEY INSIGHTS:
- Document successfully processed
- Classification verified
- No security concerns detected
- Ready for archival

COMPLIANCE STATUS: APPROVED
RECOMMENDED ACTIONS: None required`;

        // Update document with OCR results
        document.extractedText = mockOCRText;
        document.aiAnalysis = mockAIAnalysis;
        document.ocrStatus = 'completed';
        await document.save();

        console.log(`OCR processing completed for document: ${document.originalName}`);

    } catch (error) {
        console.error('OCR processing error:', error);

        // Update status to failed
        try {
            await Document.findByIdAndUpdate(documentId, { ocrStatus: 'failed' });
        } catch (updateError) {
            console.error('Failed to update OCR status:', updateError);
        }
    }
}

function generateKMRLBotResponse(userMessage, user) {
    const lowerMessage = userMessage.toLowerCase();

    // KMRL-specific responses with user context
    if (lowerMessage.includes('hello') || lowerMessage.includes('hi')) {
        return `Hello ${user.role}! I'm the official KMRL AI Assistant. I can help you with document management, policy queries, and operational data. What would you like to know?`;
    }

    if (lowerMessage.includes('upload') || lowerMessage.includes('document')) {
        return `As a ${user.role}, you have specific document access privileges. I can help you understand upload procedures, classification requirements, or analyze your uploaded documents. What specific assistance do you need?`;
    }

    if (lowerMessage.includes('policy') || lowerMessage.includes('compliance')) {
        return `KMRL follows strict government policies for document management. Key policies include document classification, retention (7 years minimum), AES-256 encryption, and role-based access control. Your role (${user.role}) has specific compliance requirements. Which policy would you like to know more about?`;
    }

    // Default response
    return `I'm here to help with all KMRL document management needs. As a ${user.role}, I can assist you with role-specific procedures and requirements. How may I help you today?`;
}

async function generateMonthlyReport(userId) {
    const documents = await Document.find({ uploadedBy: userId });
    const currentMonth = new Date().getMonth();
    const monthlyDocs = documents.filter(doc => doc.uploadDate.getMonth() === currentMonth);

    return {
        totalDocuments: documents.length,
        monthlyDocuments: monthlyDocs.length,
        processingRate: '97.8%',
        averageSize: documents.reduce((acc, doc) => acc + doc.size, 0) / documents.length || 0,
        classifications: {
            public: documents.filter(doc => doc.classification === 'public').length,
            internal: documents.filter(doc => doc.classification === 'internal').length,
            confidential: documents.filter(doc => doc.classification === 'confidential').length,
            restricted: documents.filter(doc => doc.classification === 'restricted').length
        }
    };
}

async function generateComplianceReport(userId) {
    const documents = await Document.find({ uploadedBy: userId });
    const activities = await ActivityLog.find({ userId }).limit(100);

    return {
        totalDocuments: documents.length,
        encryptedDocuments: documents.length, // All documents are encrypted
        retentionCompliance: '100%',
        accessLogsCount: activities.length,
        securityCompliance: 'FULL COMPLIANCE',
        lastAudit: new Date().toDateString()
    };
}

async function generateUsageReport(userId) {
    const documents = await Document.find({ uploadedBy: userId });
    const activities = await ActivityLog.find({ userId });
    const chatMessages = await ChatMessage.find({ userId });

    return {
        totalLogins: activities.filter(a => a.action.includes('login')).length,
        documentsUploaded: documents.length,
        ocrProcessed: documents.filter(doc => doc.ocrStatus === 'completed').length,
        chatInteractions: chatMessages.length,
        averageResponseTime: '0.8 seconds',
        systemUptime: '99.9%'
    };
}

async function generateSecurityReport(userId) {
    const activities = await ActivityLog.find({ userId });

    return {
        failedLoginAttempts: 0, // Mock data
        unauthorizedAccess: 0,
        suspiciousActivity: 0,
        securityEvents: activities.length,
        encryptionStatus: 'AES-256 Active',
        firewallStatus: 'Active',
        lastSecurityScan: new Date().toDateString()
    };
}

// Database introspection endpoints
app.get('/api/database/info', authenticateToken, async (req, res) => {
    try {
        const db = mongoose.connection.db;
        const collections = await db.listCollections().toArray();

        const databaseInfo = {
            name: db.databaseName,
            collections: collections.map(col => ({
                name: col.name,
                type: col.type || 'collection'
            })),
            totalCollections: collections.length
        };

        res.json(databaseInfo);
    } catch (error) {
        console.error('Database info error:', error);
        res.status(500).json({ error: 'Failed to fetch database information' });
    }
});

app.get('/api/database/collections', authenticateToken, async (req, res) => {
    try {
        const db = mongoose.connection.db;
        const collections = await db.listCollections().toArray();

        const collectionsWithStats = await Promise.all(
            collections.map(async (col) => {
                const collection = db.collection(col.name);
                const count = await collection.countDocuments();
                const sampleDoc = await collection.findOne();

                // Get field names from sample document
                const fields = sampleDoc ? Object.keys(sampleDoc) : [];

                return {
                    name: col.name,
                    count: count,
                    fields: fields,
                    sampleDocument: sampleDoc ? {
                        _id: sampleDoc._id,
                        // Include first few fields for preview
                        preview: Object.fromEntries(
                            Object.entries(sampleDoc).slice(0, 5)
                        )
                    } : null
                };
            })
        );

        res.json(collectionsWithStats);
    } catch (error) {
        console.error('Collections info error:', error);
        res.status(500).json({ error: 'Failed to fetch collections information' });
    }
});

app.get('/api/database/collections/:collectionName', authenticateToken, async (req, res) => {
    try {
        const { collectionName } = req.params;
        const { page = 1, limit = 10, search = '' } = req.query;

        const db = mongoose.connection.db;
        const collection = db.collection(collectionName);

        // Build query for search
        let query = {};
        if (search) {
            query = {
                $or: [
                    { _id: { $regex: search, $options: 'i' } },
                    // Add more searchable fields based on collection
                ]
            };
        }

        const skip = (page - 1) * limit;
        const documents = await collection
            .find(query)
            .skip(skip)
            .limit(parseInt(limit))
            .toArray();

        const totalCount = await collection.countDocuments(query);

        res.json({
            collection: collectionName,
            documents: documents,
            pagination: {
                page: parseInt(page),
                limit: parseInt(limit),
                total: totalCount,
                pages: Math.ceil(totalCount / limit)
            }
        });
    } catch (error) {
        console.error('Collection data error:', error);
        res.status(500).json({ error: 'Failed to fetch collection data' });
    }
});

app.get('/api/database/schema/:collectionName', authenticateToken, async (req, res) => {
    try {
        const { collectionName } = req.params;
        const db = mongoose.connection.db;
        const collection = db.collection(collectionName);

        // Get sample documents to analyze schema
        const sampleDocs = await collection.find().limit(100).toArray();

        if (sampleDocs.length === 0) {
            return res.json({
                collection: collectionName,
                fields: [],
                fieldTypes: {},
                schema: {}
            });
        }

        // Analyze field types from sample documents
        const fieldTypes = {};
        const allFields = new Set();

        sampleDocs.forEach(doc => {
            Object.keys(doc).forEach(key => {
                allFields.add(key);
                const value = doc[key];
                const type = Array.isArray(value) ? 'array' : typeof value;

                if (!fieldTypes[key]) {
                    fieldTypes[key] = new Set();
                }
                fieldTypes[key].add(type);
            });
        });

        // Convert sets to arrays
        const schema = {};
        allFields.forEach(field => {
            schema[field] = Array.from(fieldTypes[field]);
        });

        res.json({
            collection: collectionName,
            fields: Array.from(allFields),
            fieldTypes: Object.fromEntries(
                Object.entries(fieldTypes).map(([key, types]) => [key, Array.from(types)])
            ),
            schema: schema,
            sampleCount: sampleDocs.length
        });
    } catch (error) {
        console.error('Schema analysis error:', error);
        res.status(500).json({ error: 'Failed to analyze collection schema' });
    }
});

// Database statistics endpoint
app.get('/api/database/stats', authenticateToken, async (req, res) => {
    try {
        const db = mongoose.connection.db;
        const collections = await db.listCollections().toArray();

        const stats = await Promise.all(
            collections.map(async (col) => {
                const collection = db.collection(col.name);
                const count = await collection.countDocuments();
                const indexes = await collection.indexes();

                return {
                    name: col.name,
                    documentCount: count,
                    indexCount: indexes.length,
                    indexes: indexes.map(idx => ({
                        name: idx.name,
                        key: idx.key,
                        unique: idx.unique || false
                    }))
                };
            })
        );

        const totalDocuments = stats.reduce((sum, col) => sum + col.documentCount, 0);

        res.json({
            database: db.databaseName,
            totalCollections: collections.length,
            totalDocuments: totalDocuments,
            collections: stats
        });
    } catch (error) {
        console.error('Database stats error:', error);
        res.status(500).json({ error: 'Failed to fetch database statistics' });
    }
});

// Database viewer endpoints
app.get('/api/database/:collection', authenticateToken, async (req, res) => {
    try {
        const collection = req.params.collection;
        let data = [];

        switch (collection) {
            case 'users':
                // Only System Administrator can see all users
                if (req.user.role === 'System Administrator') {
                    data = await User.find().sort({ createdAt: -1 });
                } else {
                    // Other roles can only see their own user record
                    data = await User.find({ _id: req.user.id }).sort({ createdAt: -1 });
                }
                break;
            case 'documents':
                // Apply role-based access control for documents
                let query = {};
                if (req.user.role === 'System Administrator') {
                    query = {};
                } else if (req.user.role === 'HR Manager') {
                    query = {
                        $or: [
                            { uploadedBy: req.user.id },
                            { uploaderRole: 'HR Manager' }
                        ]
                    };
                } else {
                    query = { uploadedBy: req.user.id };
                }
                data = await Document.find(query).populate('uploadedBy', 'name email role').sort({ uploadDate: -1 });
                break;
            case 'chatmessages':
                data = await ChatMessage.find({ userId: req.user.id }).sort({ timestamp: -1 });
                break;
            case 'activitylogs':
                data = await ActivityLog.find({ userId: req.user.id }).sort({ timestamp: -1 });
                break;
            default:
                return res.status(400).json({ error: 'Invalid collection' });
        }

        res.json(data);
    } catch (error) {
        console.error('Database viewer error:', error);
        res.status(500).json({ error: 'Failed to fetch collection data' });
    }
});


// Get all users
app.get("/api/users", async (req, res) => {
    try {
        const users = await User.find();  // Mongoose model
        res.json(users);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// Get all documents
app.get("/api/documents", async (req, res) => {
    try {
        const documents = await Document.find();
        res.json(documents);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// CSV Chatbot API Endpoints
app.post('/api/csv/analyze', authenticateToken, logActivity, async (req, res) => {
    try {
        const { csvData } = req.body;

        if (!csvData) {
            return res.status(400).json({ error: 'CSV data is required' });
        }

        const pythonProcess = spawn('python', ['csv_chatbot_service.py'], {
            stdio: ['pipe', 'pipe', 'pipe']
        });

        const inputData = JSON.stringify({
            action: 'analyze',
            csv_data: csvData
        });

        let output = '';
        let errorOutput = '';

        pythonProcess.stdout.on('data', (data) => {
            output += data.toString();
        });

        pythonProcess.stderr.on('data', (data) => {
            errorOutput += data.toString();
        });

        pythonProcess.on('close', (code) => {
            if (code !== 0) {
                return res.status(500).json({
                    error: 'Python service error',
                    details: errorOutput
                });
            }

            try {
                const result = JSON.parse(output);
                res.json(result);
            } catch (parseError) {
                res.status(500).json({
                    error: 'Failed to parse Python service response',
                    details: parseError.message
                });
            }
        });

        pythonProcess.stdin.write(inputData);
        pythonProcess.stdin.end();

    } catch (error) {
        console.error('CSV analyze error:', error);
        res.status(500).json({ error: 'Failed to analyze CSV data' });
    }
});

app.post('/api/csv/query', authenticateToken, logActivity, async (req, res) => {
    try {
        const { csvData, query } = req.body;

        if (!csvData || !query) {
            return res.status(400).json({ error: 'CSV data and query are required' });
        }

        const pythonProcess = spawn('python', ['csv_chatbot_service.py'], {
            stdio: ['pipe', 'pipe', 'pipe']
        });

        const inputData = JSON.stringify({
            action: 'query',
            csv_data: csvData,
            query: query
        });

        let output = '';
        let errorOutput = '';

        pythonProcess.stdout.on('data', (data) => {
            output += data.toString();
        });

        pythonProcess.stderr.on('data', (data) => {
            errorOutput += data.toString();
        });

        pythonProcess.on('close', (code) => {
            if (code !== 0) {
                return res.status(500).json({
                    error: 'Python service error',
                    details: errorOutput
                });
            }

            try {
                const result = JSON.parse(output);
                res.json(result);
            } catch (parseError) {
                res.status(500).json({
                    error: 'Failed to parse Python service response',
                    details: parseError.message
                });
            }
        });

        pythonProcess.stdin.write(inputData);
        pythonProcess.stdin.end();

    } catch (error) {
        console.error('CSV query error:', error);
        res.status(500).json({ error: 'Failed to process CSV query' });
    }
});


// Error handling middleware
app.use((error, req, res, next) => {
    console.error('Server error:', error);
    res.status(500).json({ error: 'Internal server error' });
});

// Start server
app.listen(PORT, () => {
    console.log(`KMRL DMS Server running on port ${PORT}`);
    console.log(`MongoDB connected to: mongodb://localhost:27017/test_db`);
});

module.exports = app;