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