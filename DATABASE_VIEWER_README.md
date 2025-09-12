# KMRL Database Viewer Integration

## Overview
The KMRL Document Management System now includes a comprehensive MongoDB database viewer that allows you to inspect your `test_db` database directly from the web interface.

## Features

### 🗄️ Database Viewer Page
- **Database Statistics**: View total collections, documents, and indexes
- **Collection Browser**: Click on any collection to view its details
- **Schema Analysis**: Automatically analyze field types and structure
- **Data Table**: Paginated view of collection documents
- **Search Functionality**: Search through documents
- **Export Capability**: Export database information as JSON

### 📊 Key Features
1. **Real-time Database Stats**
   - Database name and connection status
   - Total number of collections
   - Total document count across all collections
   - Total index count

2. **Collection Management**
   - Visual collection cards with document counts
   - Field count and data availability indicators
   - Click to drill down into collection details

3. **Schema Inspection**
   - Automatic field type detection
   - Sample document analysis
   - Field type mapping (string, number, object, array, etc.)

4. **Data Exploration**
   - Paginated document viewing (10 per page)
   - Search functionality across documents
   - JSON formatting for complex objects
   - Truncated display for long text fields

## How to Use

### 1. Start the System
```bash
# Install dependencies (if not already done)
npm install

# Start the server
npm start
```

### 2. Access the Database Viewer
1. Open your browser and go to `http://localhost:3000`
2. Login with your credentials
3. Click on "🗄️ Database Viewer" in the sidebar
4. The system will automatically load your `test_db` database information

### 3. Explore Collections
1. View the database overview statistics
2. Click on any collection card to see its details
3. Examine the schema information to understand field types
4. Browse through the actual data in the table view
5. Use the search box to find specific documents

### 4. Export Data
- Click "💾 Export Database Info" to download a JSON file with complete database statistics

## API Endpoints

The following new API endpoints have been added:

- `GET /api/database/info` - Get basic database information
- `GET /api/database/collections` - List all collections with statistics
- `GET /api/database/collections/:name` - Get collection data with pagination
- `GET /api/database/schema/:name` - Analyze collection schema
- `GET /api/database/stats` - Get comprehensive database statistics

## Database Connection

The system is configured to connect to:
- **Database**: `test_db`
- **Host**: `localhost:27017`
- **Connection**: MongoDB with Mongoose

## Security Features

- All database access requires authentication
- Users can only view collections they have access to
- Activity logging for all database operations
- Secure token-based authentication

## Testing the Integration

Run the test script to verify your MongoDB connection:

```bash
node test_mongodb.js
```

This will:
- Connect to your `test_db` database
- List all collections
- Show document counts and indexes
- Display sample field information

## Troubleshooting

### Common Issues

1. **"No Collections Found"**
   - Ensure MongoDB is running
   - Check that `test_db` database exists
   - Verify connection string in `server.js`

2. **Connection Errors**
   - Make sure MongoDB is installed and running
   - Check if port 27017 is available
   - Verify database permissions

3. **Empty Collections**
   - Add some test data to your collections
   - The system will show "No documents found" for empty collections

### Getting Help

If you encounter issues:
1. Check the browser console for error messages
2. Check the server console for backend errors
3. Verify MongoDB is running: `mongod --version`
4. Test connection: `mongo test_db`

## Next Steps

With the database viewer integrated, you can now:
- Monitor your database health in real-time
- Inspect data structure and content
- Debug data-related issues
- Export database information for analysis
- Search and filter through your data

The database viewer provides a powerful interface for managing and understanding your MongoDB data directly within the KMRL Document Management System.
