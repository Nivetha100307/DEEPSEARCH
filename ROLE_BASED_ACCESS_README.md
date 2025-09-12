# 🔐 Role-Based Access Control Implementation

## Overview
The KMRL Document Management System now implements comprehensive role-based access control (RBAC) where different user roles have different levels of access to documents and system features.

## 🎯 Access Control Rules

### **System Administrator**
- **Document Access**: Can view ALL documents in the system
- **User Management**: Can view all users in the database
- **Database Access**: Full access to all collections
- **Access Level**: "All Documents"

### **HR Manager**
- **Document Access**: Can view HR documents + their own documents
- **User Management**: Can only view their own user record
- **Database Access**: Limited to their own data + HR documents
- **Access Level**: "HR Documents + Own"

### **Other Roles** (Finance Analyst, Project Manager, Operations Manager, Safety Officer, Technical Officer)
- **Document Access**: Can only view their own uploaded documents
- **User Management**: Can only view their own user record
- **Database Access**: Limited to their own data only
- **Access Level**: "Own Documents Only"

## 🛠️ Implementation Details

### **Backend Changes**

1. **Document Retrieval (`/api/documents`)**
   ```javascript
   // Role-based query building
   if (req.user.role === 'System Administrator') {
       query = {}; // All documents
   } else if (req.user.role === 'HR Manager') {
       query = {
           $or: [
               { uploadedBy: req.user.id },
               { uploaderRole: 'HR Manager' }
           ]
       };
   } else {
       query = { uploadedBy: req.user.id }; // Own documents only
   }
   ```

2. **Dashboard Statistics (`/api/dashboard/stats`)**
   - Statistics are calculated based on role-based document access
   - Includes access level information in response

3. **Database Viewer (`/api/database/:collection`)**
   - Users collection: Only System Admin can see all users
   - Documents collection: Role-based filtering applied
   - Other collections: User-specific data only

### **Frontend Changes**

1. **Dashboard Display**
   - Shows user's access level in the statistics card
   - Displays role-based access information panel
   - Real-time updates based on user role

2. **Document Registry**
   - Only shows documents the user has access to
   - Role-based filtering applied automatically

## 🧪 Testing the Implementation

### **Test Users Created**
Run the test script to create test users:
```bash
node test_role_access.js
```

**Test Credentials:**
- **HR Manager**: `hr.manager@kmrl.gov.in` / `password123`
- **Finance Analyst**: `finance.analyst@kmrl.gov.in` / `password123`
- **System Administrator**: `admin@kmrl.gov.in` / `password123`

### **Test Documents Created**
- **HR Policy 2024.pdf** (uploaded by HR Manager)
- **Employee Data.xlsx** (uploaded by HR Manager)
- **Finance Report Q1.pdf** (uploaded by Finance Analyst)
- **System Configuration.json** (uploaded by System Administrator)

## 🔍 How to Test

1. **Start the server:**
   ```bash
   npm start
   ```

2. **Test different roles:**
   - Login as HR Manager → Should see HR documents + own documents
   - Login as Finance Analyst → Should see only own documents
   - Login as System Administrator → Should see all documents

3. **Verify access control:**
   - Check dashboard statistics show correct document counts
   - Verify document registry shows only accessible documents
   - Confirm database viewer respects role permissions

## 📊 Access Matrix

| Role | Own Documents | HR Documents | All Documents | User Management |
|------|---------------|--------------|---------------|-----------------|
| System Administrator | ✅ | ✅ | ✅ | ✅ (All users) |
| HR Manager | ✅ | ✅ | ❌ | ❌ (Own only) |
| Finance Analyst | ✅ | ❌ | ❌ | ❌ (Own only) |
| Project Manager | ✅ | ❌ | ❌ | ❌ (Own only) |
| Operations Manager | ✅ | ❌ | ❌ | ❌ (Own only) |
| Safety Officer | ✅ | ❌ | ❌ | ❌ (Own only) |
| Technical Officer | ✅ | ❌ | ❌ | ❌ (Own only) |

## 🔒 Security Features

1. **Server-Side Enforcement**: All access control is enforced on the server side
2. **JWT Token Validation**: User roles are extracted from JWT tokens
3. **Database-Level Filtering**: Queries are filtered at the database level
4. **Activity Logging**: All access attempts are logged with user information
5. **Role Validation**: User roles are validated against allowed enum values

## 🚀 Benefits

1. **Data Isolation**: Users only see documents they're authorized to access
2. **Compliance**: Meets government security requirements
3. **Audit Trail**: All access is logged for security auditing
4. **Scalable**: Easy to add new roles and permissions
5. **User-Friendly**: Clear indication of access levels in the UI

## 🔧 Configuration

### **Adding New Roles**
To add new roles, update the enum in the User schema:
```javascript
role: {
    type: String,
    required: true,
    enum: ['Finance Analyst', 'HR Manager', 'System Administrator',
        'Project Manager', 'Operations Manager', 'Safety Officer', 
        'Technical Officer', 'NEW_ROLE'] // Add new role here
}
```

### **Modifying Access Rules**
Update the query building logic in the API endpoints to change access patterns.

## 📝 Notes

- **HR Documents**: Documents uploaded by users with "HR Manager" role
- **Own Documents**: Documents uploaded by the current user
- **All Documents**: Every document in the system (System Admin only)
- **Real-time Updates**: Access control is applied in real-time as users navigate
- **Session Management**: Access control persists throughout the user session

The role-based access control system is now fully implemented and ready for production use! 🎉
