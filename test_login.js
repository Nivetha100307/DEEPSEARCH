// Test login functionality
const https = require('https');
const http = require('http');

const API_BASE_URL = 'http://localhost:3000/api';

function testLogin(email, password, role) {
    return new Promise((resolve) => {
        console.log(`\n🔍 Testing login for: ${email} (${role})`);

        const postData = JSON.stringify({ email, password, role });

        const options = {
            hostname: 'localhost',
            port: 3000,
            path: '/api/auth/login',
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Content-Length': Buffer.byteLength(postData)
            }
        };

        const req = http.request(options, (res) => {
            let data = '';

            res.on('data', (chunk) => {
                data += chunk;
            });

            res.on('end', () => {
                try {
                    const responseData = JSON.parse(data);

                    if (res.statusCode === 200) {
                        console.log(`✅ Login successful for ${role}`);
                        console.log(`   User: ${responseData.user.name}`);
                        console.log(`   Role: ${responseData.user.role}`);
                        resolve(true);
                    } else {
                        console.log(`❌ Login failed for ${role}: ${responseData.error}`);
                        resolve(false);
                    }
                } catch (parseError) {
                    console.log(`❌ Parse error for ${role}: ${parseError.message}`);
                    console.log(`   Response: ${data}`);
                    resolve(false);
                }
            });
        });

        req.on('error', (error) => {
            console.log(`❌ Network error for ${role}: ${error.message}`);
            resolve(false);
        });

        req.write(postData);
        req.end();
    });
}

async function main() {
    console.log('🚀 Testing KMRL Login System');
    console.log('='.repeat(40));

    // Test credentials
    const testUsers = [
        { email: 'hr.manager@kmrl.gov.in', password: 'password123', role: 'HR Manager' },
        { email: 'finance.analyst@kmrl.gov.in', password: 'password123', role: 'Finance Analyst' },
        { email: 'admin@kmrl.gov.in', password: 'password123', role: 'System Administrator' }
    ];

    let successCount = 0;

    for (const user of testUsers) {
        const success = await testLogin(user.email, user.password, user.role);
        if (success) successCount++;
    }

    console.log(`\n📊 Results: ${successCount}/${testUsers.length} logins successful`);

    if (successCount === 0) {
        console.log('\n❌ All logins failed. Possible issues:');
        console.log('1. Server is not running (run: npm start)');
        console.log('2. Database connection issues');
        console.log('3. Port 3000 is blocked');
    } else if (successCount < testUsers.length) {
        console.log('\n⚠️  Some logins failed. Check server logs for details.');
    } else {
        console.log('\n🎉 All logins working correctly!');
    }
}

main().catch(console.error);
