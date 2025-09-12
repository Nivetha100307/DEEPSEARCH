// Check users in database
const mongoose = require('mongoose');

// Connect to test_db
mongoose.connect('mongodb://localhost:27017/test_db');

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

const User = mongoose.model('User', userSchema);

mongoose.connection.on('error', console.error.bind(console, 'MongoDB connection error:'));
mongoose.connection.once('open', async () => {
    console.log('✅ Connected to MongoDB test_db successfully');

    try {
        const users = await User.find();
        console.log('\n👥 Users in database:');
        if (users.length === 0) {
            console.log('  No users found in database');
        } else {
            users.forEach(user => {
                console.log(`  - ${user.email} (${user.role}) - Active: ${user.isActive}`);
            });
        }

        // Check if test users exist
        const testEmails = [
            'hr.manager@kmrl.gov.in',
            'finance.analyst@kmrl.gov.in',
            'admin@kmrl.gov.in'
        ];

        console.log('\n🔍 Checking test users:');
        for (const email of testEmails) {
            const user = await User.findOne({ email });
            if (user) {
                console.log(`  ✅ ${email} - Found (${user.role})`);
            } else {
                console.log(`  ❌ ${email} - Not found`);
            }
        }

    } catch (error) {
        console.error('❌ Error:', error);
    } finally {
        await mongoose.connection.close();
        console.log('\n🔌 Database connection closed.');
    }
});
