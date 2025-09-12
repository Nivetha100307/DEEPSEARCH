// Test script to demonstrate role-based access control
const mongoose = require('mongoose');

// Connect to test_db
mongoose.connect('mongodb://localhost:27017/test_db');

const db = mongoose.connection;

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

const User = mongoose.model('User', userSchema);
const Document = mongoose.model('Document', documentSchema);

db.on('error', console.error.bind(console, 'MongoDB connection error:'));
db.once('open', async () => {
    console.log('✅ Connected to MongoDB test_db successfully');

    try {
        // Create test users with different roles
        console.log('\n👥 Creating test users...');

        const testUsers = [
            {
                email: 'hr.manager@kmrl.gov.in',
                password: 'password123',
                name: 'HR Manager',
                role: 'HR Manager'
            },
            {
                email: 'finance.analyst@kmrl.gov.in',
                password: 'password123',
                name: 'Finance Analyst',
                role: 'Finance Analyst'
            },
            {
                email: 'admin@kmrl.gov.in',
                password: 'password123',
                name: 'System Administrator',
                role: 'System Administrator'
            }
        ];

        const createdUsers = [];
        for (const userData of testUsers) {
            let user = await User.findOne({ email: userData.email });
            if (!user) {
                user = new User(userData);
                await user.save();
                console.log(`  ✅ Created ${userData.role}: ${userData.email}`);
            } else {
                console.log(`  ℹ️  User already exists: ${userData.email}`);
            }
            createdUsers.push(user);
        }

        // Create test documents with different uploaders
        console.log('\n📄 Creating test documents...');

        const testDocuments = [
            {
                filename: 'hr_policy_2024.pdf',
                originalName: 'HR Policy 2024.pdf',
                mimetype: 'application/pdf',
                size: 1024000,
                filePath: '/uploads/hr_policy_2024.pdf',
                uploadedBy: createdUsers[0]._id, // HR Manager
                uploaderRole: 'HR Manager',
                classification: 'confidential'
            },
            {
                filename: 'finance_report_q1.pdf',
                originalName: 'Finance Report Q1.pdf',
                mimetype: 'application/pdf',
                size: 2048000,
                filePath: '/uploads/finance_report_q1.pdf',
                uploadedBy: createdUsers[1]._id, // Finance Analyst
                uploaderRole: 'Finance Analyst',
                classification: 'restricted'
            },
            {
                filename: 'hr_employee_data.xlsx',
                originalName: 'Employee Data.xlsx',
                mimetype: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                size: 512000,
                filePath: '/uploads/hr_employee_data.xlsx',
                uploadedBy: createdUsers[0]._id, // HR Manager
                uploaderRole: 'HR Manager',
                classification: 'restricted'
            },
            {
                filename: 'system_config.json',
                originalName: 'System Configuration.json',
                mimetype: 'application/json',
                size: 256000,
                filePath: '/uploads/system_config.json',
                uploadedBy: createdUsers[2]._id, // System Administrator
                uploaderRole: 'System Administrator',
                classification: 'confidential'
            }
        ];

        for (const docData of testDocuments) {
            let doc = await Document.findOne({ filename: docData.filename });
            if (!doc) {
                doc = new Document(docData);
                await doc.save();
                console.log(`  ✅ Created document: ${docData.originalName} (${docData.uploaderRole})`);
            } else {
                console.log(`  ℹ️  Document already exists: ${docData.originalName}`);
            }
        }

        // Test role-based access
        console.log('\n🔐 Testing Role-Based Access Control...');

        const users = await User.find();
        for (const user of users) {
            console.log(`\n👤 Testing access for: ${user.name} (${user.role})`);

            let query = {};
            if (user.role === 'System Administrator') {
                query = {};
            } else if (user.role === 'HR Manager') {
                query = {
                    $or: [
                        { uploadedBy: user._id },
                        { uploaderRole: 'HR Manager' }
                    ]
                };
            } else {
                query = { uploadedBy: user._id };
            }

            const accessibleDocs = await Document.find(query).populate('uploadedBy', 'name role');
            console.log(`  📊 Can access ${accessibleDocs.length} documents:`);

            accessibleDocs.forEach(doc => {
                console.log(`    - ${doc.originalName} (uploaded by: ${doc.uploadedBy.name})`);
            });
        }

        console.log('\n✅ Role-based access control test completed!');
        console.log('\n🚀 You can now:');
        console.log('  1. Start the server: npm start');
        console.log('  2. Login with different roles:');
        console.log('     - HR Manager: hr.manager@kmrl.gov.in');
        console.log('     - Finance Analyst: finance.analyst@kmrl.gov.in');
        console.log('     - System Administrator: admin@kmrl.gov.in');
        console.log('  3. Notice how each role sees different documents!');

    } catch (error) {
        console.error('❌ Error during test:', error);
    } finally {
        await mongoose.connection.close();
        console.log('\n🔌 Database connection closed.');
    }
});
