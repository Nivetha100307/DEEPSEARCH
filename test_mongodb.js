// Test script to verify MongoDB integration
const mongoose = require('mongoose');

// Connect to test_db (removed deprecated options)
mongoose.connect('mongodb://localhost:27017/test_db');

const db = mongoose.connection;

db.on('error', console.error.bind(console, 'MongoDB connection error:'));
db.once('open', async () => {
    console.log('✅ Connected to MongoDB test_db successfully');

    try {
        // Use the native MongoDB driver directly
        const nativeDb = db.db;

        // List all collections using native driver
        const collections = await nativeDb.listCollections().toArray();
        console.log('\n📁 Collections in test_db:');
        collections.forEach(col => {
            console.log(`  - ${col.name} (${col.type || 'collection'})`);
        });

        // Get collection statistics
        console.log('\n📊 Collection Statistics:');
        for (const col of collections) {
            const collection = nativeDb.collection(col.name);
            const count = await collection.countDocuments();
            const indexes = await collection.indexes();

            console.log(`\n  ${col.name}:`);
            console.log(`    Documents: ${count}`);
            console.log(`    Indexes: ${indexes.length}`);

            if (count > 0) {
                // Get a sample document
                const sample = await collection.findOne();
                console.log(`    Sample fields: ${Object.keys(sample).join(', ')}`);
            }
        }

        console.log('\n✅ MongoDB integration test completed successfully!');
        console.log('\n🚀 You can now:');
        console.log('  1. Start the server: npm start');
        console.log('  2. Open http://localhost:3000');
        console.log('  3. Login to the system');
        console.log('  4. Navigate to "Database Viewer" in the sidebar');
        console.log('  5. View your MongoDB collections and data');

    } catch (error) {
        console.error('❌ Error during test:', error);
    } finally {
        await mongoose.connection.close();
        console.log('\n🔌 Database connection closed.');
    }
});
