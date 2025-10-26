# TimeWave API Documentation

## Overview
TimeWave is a comprehensive attendance and task management system built with Django REST Framework. It provides features for tracking employee attendance, managing tasks with Google Tasks integration, generating reports, and handling group-based permissions.

## Base URL
```
http://localhost:8000/api
```

## Authentication
The API uses JWT (JSON Web Token) authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

### Authentication Endpoints

#### 1. User Registration
**Endpoint:** `POST /api/auth/users/`  
**Permission:** Public  
**Description:** Register a new user account

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "re_password": "password123",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "first_name": "John",
  "last_name": "Doe"
}
```

#### 2. Login (Obtain JWT Token)
**Endpoint:** `POST /api/auth/jwt/create/`  
**Permission:** Public  
**Description:** Obtain access and refresh tokens

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:** `200 OK`
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### 3. Refresh Token
**Endpoint:** `POST /api/auth/jwt/refresh/`  
**Permission:** Public  
**Description:** Refresh access token using refresh token

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response:** `200 OK`
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

## Attendance Management

### Attendance Endpoints

#### 1. List Attendance Records
**Endpoint:** `GET /api/attendances/attendance/`  
**Permission:** Authenticated  
**Description:** Get attendance records for the authenticated user

**Headers:**
- `groupId` (optional): Filter by group ID
- `selectedmonth` (optional): Filter by month (format: YYYY-MM)

**Query Parameters:**
- `daily_detail` (optional): Set to true for detailed daily records
- `date` (optional): Specific date for daily details (format: YYYY-MM-DD)

**Response:** `200 OK`
```json
[
  {
    "date": "2024-10-20",
    "total_hours": "8:30",
    "total_records": 2
  }
]
```

**With daily_detail=true:**
```json
[
  {
    "id": 1,
    "user": 1,
    "group": 1,
    "date": "2024-10-20",
    "arrival_time": "09:00:00",
    "exit_time": "17:30:00"
  }
]
```

#### 2. Create Attendance Record
**Endpoint:** `POST /api/attendances/attendance/`  
**Permission:** Authenticated  
**Description:** Create a new attendance record

**Request Body:**
```json
{
  "group": 1,
  "date": "2024-10-20",
  "arrival_time": "09:00:00",
  "exit_time": "17:30:00",
  "created_at": "2024-10-20"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "user": 1,
  "group": 1,
  "date": "2024-10-20",
  "arrival_time": "09:00:00",
  "exit_time": "17:30:00"
}
```

#### 3. Update Attendance Record
**Endpoint:** `PUT /api/attendances/attendance/{id}/`  
**Permission:** Authenticated (Owner only)  
**Description:** Update an existing attendance record by ID

**Path Parameters:**
- `id` (required): Attendance record ID

**Request Body:**
```json
{
  "arrival_time": "09:15:00",
  "exit_time": "18:00:00"
}
```

**Response:** `200 OK`

**Example:**
```bash
PUT /api/attendances/attendance/123/
```

#### 4. Delete Attendance Record
**Endpoint:** `DELETE /api/attendances/attendance/{id}/`  
**Permission:** Authenticated (Owner only)  
**Description:** Delete an attendance record by ID

**Path Parameters:**
- `id` (required): Attendance record ID

**Headers:**
- `groupId` (optional): If provided, verifies the record belongs to this group

**Response:** `204 No Content`

**Example:**
```bash
DELETE /api/attendances/attendance/123/
```

---

### Attendance Request Endpoints

#### 1. List Attendance Requests
**Endpoint:** `GET /api/attendances/attendance-requests/`  
**Permission:** Authenticated  
**Description:** Get attendance modification requests

**Headers:**
- `groupId` (optional): Filter by group
- `showAll` (optional): "true" for admins to see all group requests
- `selectedmonth` (optional): Filter by month (YYYY-MM or jYYYY-MM for Jalali)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "user": 1,
    "group": 1,
    "created_at": "2024-10-20T10:00:00Z",
    "status": "pending",
    "requested_arrival_time": "09:00:00",
    "requested_exit_time": "17:00:00",
    "reviewed_at": null,
    "attendance": 1,
    "reason": "Forgot to clock in",
    "original_in": "09:30:00",
    "original_out": "17:30:00"
  }
]
```

#### 2. Create Attendance Request
**Endpoint:** `POST /api/attendances/attendance-requests/`  
**Permission:** Authenticated  
**Description:** Create a new attendance modification request

**Request Body:**
```json
{
  "group": 1,
  "requested_arrival_time": "09:00:00",
  "requested_exit_time": "17:00:00",
  "reason": "Forgot to clock in",
  "attendance_id": 1,
  "created_at": "2024-10-20"
}
```

**Response:** `201 Created`

#### 3. Update Attendance Request (Approve/Reject)
**Endpoint:** `PUT /api/attendances/attendance-requests/{id}/`  
**Permission:** Authenticated (Admin or Owner)  
**Description:** Update request status (approve/reject) by ID

**Path Parameters:**
- `id` (required): Attendance request ID

**Request Body:**
```json
{
  "status": "approved"
}
```

**Response:** `200 OK`

**Note:** When status is set to "approved", the system automatically updates the linked attendance record with the requested times.

**Example:**
```bash
PUT /api/attendances/attendance-requests/45/
Body: {"status": "approved"}
```

---

### User Lookup

#### Get User by Email or ID
**Endpoint:** `POST /api/attendances/users/get_by_email/`  
**Permission:** Authenticated  
**Description:** Look up user information

**Request Body:**
```json
{
  "email": "user@example.com"
}
```
OR
```json
{
  "id": 1
}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username"
}
```

---

## Group Management

### Group Endpoints

#### 1. List Groups
**Endpoint:** `GET /api/groups/group/`  
**Permission:** Authenticated  
**Description:** Get all groups where user is a member

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "Development Team",
    "description": "Software development group",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### 2. Create Group
**Endpoint:** `POST /api/groups/group/`  
**Permission:** Authenticated  
**Description:** Create a new group (creator becomes admin)

**Request Body:**
```json
{
  "name": "Marketing Team",
  "description": "Marketing department group"
}
```

**Response:** `201 Created`

#### 3. Get Group Details
**Endpoint:** `GET /api/groups/{id}/details/`  
**Permission:** Authenticated (Member only)  
**Description:** Get detailed group information including members

**Response:** `200 OK`
```json
{
  "status": "success",
  "data": {
    "group": {
      "id": 1,
      "name": "Development Team",
      "description": "Software development group",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z",
      "members": [
        {
          "id": "1",
          "name": "John Doe",
          "email": "john@example.com",
          "role": "admin",
          "joined_at": "2024-01-01T00:00:00Z"
        }
      ],
      "settings": {
        "is_private": false,
        "allow_invites": true,
        "notifications": "all"
      }
    }
  }
}
```

#### 4. Update Group
**Endpoint:** `PUT /api/groups/group/{id}/`  
**Permission:** Authenticated (Admin only)  
**Description:** Update group information (restricted group cannot be edited)

**Request Body:**
```json
{
  "name": "Updated Team Name",
  "description": "Updated description"
}
```

**Response:** `200 OK`

#### 5. Delete Group
**Endpoint:** `DELETE /api/groups/group/{id}/`  
**Permission:** Authenticated (Admin only)  
**Description:** Delete a group (restricted group cannot be deleted)

**Response:** `204 No Content`

---

### Group Membership Endpoints

#### 1. Add Members to Group
**Endpoint:** `POST /api/groups/group-memberships/`  
**Permission:** Authenticated (Admin only)  
**Description:** Add users to a group

**Request Body:**
```json
{
  "group": 1,
  "users": [
    {
      "id": 2,
      "role": "member"
    },
    {
      "id": 3,
      "role": "admin"
    }
  ]
}
```

**Response:** `201 Created`
```json
[
  {
    "id": 1,
    "user": 2,
    "group": 1,
    "role": "member"
  }
]
```

---

## Task Management

### Task Endpoints

#### 1. Create Task
**Endpoint:** `POST /api/tasks/add/`  
**Permission:** Authenticated  
**Description:** Create a new task with optional Google Tasks sync

**Request Body:**
```json
{
  "title": "Complete project documentation",
  "due_date": "2024-10-25T17:00:00Z",
  "group_id": 1,
  "sync_with_google": true
}
```

**Response:** `200 OK`
```json
{
  "message": "Task created successfully",
  "task": {
    "id": 1,
    "title": "Complete project documentation",
    "due_date": "2024-10-25T17:00:00Z",
    "created_by": "username",
    "assigned_to": "username",
    "group": {
      "id": 1,
      "name": "Development Team"
    },
    "google_task_id": "MTIzNDU2Nzg5",
    "created_at": "2024-10-20T10:00:00Z",
    "is_complete": false,
    "completed_at": null
  }
}
```

#### 2. List Tasks
**Endpoint:** `GET /api/tasks/list/`  
**Permission:** Authenticated  
**Description:** Get all tasks assigned to the user

**Query Parameters:**
- `group_id` (optional): Filter by group

**Response:** `200 OK`
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Complete project documentation",
      "due_date": "2024-10-25T17:00:00Z",
      "created_by": "username",
      "assigned_to": "username",
      "group": {
        "id": 1,
        "name": "Development Team"
      },
      "google_task_id": "MTIzNDU2Nzg5",
      "created_at": "2024-10-20T10:00:00Z",
      "is_complete": false,
      "completed_at": null
    }
  ]
}
```

#### 3. Get Task Details
**Endpoint:** `GET /api/tasks/{task_id}/`  
**Permission:** Authenticated (Owner only)  
**Description:** Get detailed information about a specific task

**Response:** `200 OK`

#### 4. Update Task
**Endpoint:** `PUT /api/tasks/{task_id}/`  
**Permission:** Authenticated (Owner only)  
**Description:** Update task information

**Request Body:**
```json
{
  "title": "Updated task title",
  "due_date": "2024-10-26T17:00:00Z",
  "group_id": 1
}
```

**Response:** `200 OK`

#### 5. Update Task Completion Status
**Endpoint:** `PATCH /api/tasks/{task_id}/complete/`  
**Permission:** Authenticated (Owner only)  
**Description:** Mark task as complete or incomplete

**Request Body:**
```json
{
  "is_complete": true
}
```

**Response:** `200 OK`

#### 6. Delete Task
**Endpoint:** `DELETE /api/tasks/{task_id}/`  
**Permission:** Authenticated (Owner only)  
**Description:** Delete a task

**Response:** `200 OK`
```json
{
  "message": "Task deleted successfully"
}
```

---

### Google Tasks Integration

#### 1. Connect Google Tasks
**Endpoint:** `GET /api/tasks/google-connect/`  
**Permission:** Authenticated  
**Description:** Get Google OAuth URL for connecting Google Tasks

**Response:** `200 OK`
```json
{
  "auth_url": "https://accounts.google.com/o/oauth2/v2/auth?...",
  "message": "Please visit this URL to connect your Google Tasks account"
}
```

#### 2. Google OAuth Callback
**Endpoint:** `GET /api/tasks/google/oauth2callback/`  
**Permission:** Public  
**Description:** Handle Google OAuth callback

**Response:** `200 OK`
```json
{
  "message": "Authorization successful",
  "access_token": "ya29.a0AfH6SMB...",
  "refresh_token": "1//0gHdP..."
}
```

#### 3. Store Google Credentials
**Endpoint:** `POST /api/tasks/store-google-credentials/`  
**Permission:** Authenticated  
**Description:** Store Google OAuth tokens

**Request Body:**
```json
{
  "access_token": "ya29.a0AfH6SMB...",
  "refresh_token": "1//0gHdP..."
}
```

**Response:** `200 OK`
```json
{
  "message": "Google credentials stored successfully"
}
```

---

## Dashboard & Analytics

### Dashboard Overview

#### Get Dashboard Overview
**Endpoint:** `GET /api/dashboard/overview/`  
**Permission:** Authenticated  
**Description:** Get comprehensive dashboard data

**Response:** `200 OK`
```json
{
  "attendance_summary": {
    "today_status": {
      "status": "present",
      "arrival_time": "09:00:00",
      "exit_time": "17:30:00",
      "group": "Development Team"
    },
    "recent_requests": [...],
    "late_arrivals": 3,
    "group_attendance": [...]
  },
  "task_summary": {
    "due_today": [...],
    "overdue": [...],
    "completion_rate": 85.5,
    "recent_activities": [...]
  },
  "analytics": {
    "monthly_attendance": [...],
    "task_trends": [...],
    "group_performance": [...]
  }
}
```

### Attendance Analytics

#### 1. Attendance Summary
**Endpoint:** `GET /api/dashboard/attendance/summary/`  
**Permission:** Authenticated  
**Description:** Get attendance summary for today, week, and month

**Response:** `200 OK`
```json
{
  "today": {
    "status": "present",
    "arrival_time": "09:00:00",
    "exit_time": "17:30:00",
    "duration": "8:30:00"
  },
  "week_summary": {
    "present_days": 5,
    "absent_days": 0,
    "late_arrivals": 1,
    "average_duration": "8:15:00"
  },
  "month_summary": {
    "attendance_rate": 95.5,
    "punctuality_rate": 90.0,
    "average_working_hours": 8.2
  }
}
```

#### 2. Attendance Trends
**Endpoint:** `GET /api/dashboard/attendance/trends/`  
**Permission:** Authenticated  
**Description:** Get attendance trends over time

**Query Parameters:**
- `days` (optional, default: 30): Number of days to analyze

**Response:** `200 OK`
```json
{
  "daily_trends": [...],
  "arrival_patterns": [...],
  "working_hours": {
    "total_hours": "168:30:00",
    "average_hours": "8:25:00"
  }
}
```

#### 3. Pending Requests
**Endpoint:** `GET /api/dashboard/attendance/requests/`  
**Permission:** Authenticated  
**Description:** Get pending attendance requests

**Response:** `200 OK`
```json
{
  "pending": [
    {
      "id": 1,
      "created_at": "2024-10-20T10:00:00Z",
      "requested_arrival_time": "09:00:00",
      "requested_exit_time": "17:00:00",
      "reason": "Forgot to clock in"
    }
  ]
}
```

### Task Analytics

#### 1. Tasks Summary
**Endpoint:** `GET /api/dashboard/tasks/summary/`  
**Permission:** Authenticated  
**Description:** Get task statistics

**Response:** `200 OK`
```json
{
  "total_tasks": {
    "total": 50,
    "active": 15,
    "completed": 35
  },
  "completed_tasks": [...],
  "completion_rate": 70.0,
  "priority_distribution": [
    {
      "priority": "high",
      "count": 10
    }
  ]
}
```

#### 2. Upcoming Tasks
**Endpoint:** `GET /api/dashboard/tasks/upcoming/`  
**Permission:** Authenticated  
**Description:** Get upcoming tasks

**Query Parameters:**
- `days` (optional, default: 7): Number of days ahead

**Response:** `200 OK`
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Complete documentation",
      "due_date": "2024-10-25",
      "group__name": "Development Team"
    }
  ]
}
```

#### 3. Overdue Tasks
**Endpoint:** `GET /api/dashboard/tasks/overdue/`  
**Permission:** Authenticated  
**Description:** Get overdue tasks

**Response:** `200 OK`
```json
{
  "tasks": [...]
}
```

---

## Reports

### Monthly Report

#### Get Monthly Attendance Report
**Endpoint:** `GET /api/reports/monthly/`  
**Permission:** Authenticated  
**Description:** Get monthly attendance statistics

**Headers:**
- `groupId` (required): Group ID
- `selectedmonth` (required): Month in YYYY-MM format

**Response:** `200 OK`
```json
{
  "total_hours": 168.5,
  "present_days": 20,
  "absent_days": 2,
  "half_days": 1,
  "overtime_hours": 15.5
}
```

### Users Attendance Report

#### Get Users Attendance Report with Excel Export
**Endpoint:** `GET /api/reports/users-attendance/`  
**Permission:** Authenticated  
**Description:** Get detailed attendance report for multiple users with Excel export

**Headers:**
- `groupId` (required): Group ID
- `selectedmonth` (required): Month in YYYY-MM format
- `userIds` (optional): Comma-separated user IDs

**Response:** `200 OK`
```json
{
  "report_data": [
    {
      "user_id": 1,
      "total_hours": 168.5,
      "present_days": 20,
      "absent_days": 2,
      "half_days": 0,
      "overtime_hours": 15.5,
      "daily_report": [
        {
          "date": "2024-10-01",
          "arrival_time": "09:00:00",
          "exit_time": "17:30:00",
          "total_hours": 8.5,
          "overtime_hours": 1.5,
          "status": "present"
        }
      ]
    }
  ],
  "excel_file_url": "http://localhost:8000/media/attendance_report_2024-10.xlsx"
}
```

---

## Profile Management

### Profile Endpoints

#### 1. Get Current User Profile
**Endpoint:** `GET /api/profiles/me/`  
**Permission:** Authenticated  
**Description:** Get the authenticated user's profile

**Response:** `200 OK`
```json
{
  "id": 1,
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_staff": false,
    "is_superuser": false,
    "permissions": []
  },
  "profile_picture": "http://localhost:8000/media/profiles/avatar.jpg",
  "bio": "Software developer",
  "phone": "+1234567890"
}
```

#### 2. Update Current User Profile
**Endpoint:** `PUT /api/profiles/me/`  
**Permission:** Authenticated  
**Description:** Update the authenticated user's profile

**Content-Type:** `multipart/form-data`

**Request Body:**
```
profile_picture: [file]
bio: "Updated bio"
phone: "+1234567890"
```

**Response:** `200 OK`

---

## Notifications

### Notification Endpoints

#### 1. List Unread Notifications
**Endpoint:** `GET /api/notifications/`  
**Permission:** Authenticated  
**Description:** Get all unread notifications for the user

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "sender": {
      "id": 2,
      "username": "admin"
    },
    "recipient": 1,
    "notification_type": "task_assignment",
    "message": "You have been assigned a new task",
    "is_read": false,
    "created_at": "2024-10-20T10:00:00Z",
    "related_object_id": 5,
    "related_object_type": "task"
  }
]
```

#### 2. Get All Notifications
**Endpoint:** `GET /api/notifications/all_notifications/`  
**Permission:** Authenticated  
**Description:** Get all notifications (including read ones)

**Response:** `200 OK`

#### 3. Mark Notification as Read
**Endpoint:** `POST /api/notifications/{id}/mark_as_read/`  
**Permission:** Authenticated  
**Description:** Mark a specific notification as read

**Response:** `200 OK`

#### 4. Mark All as Read
**Endpoint:** `POST /api/notifications/mark_all_as_read/`  
**Permission:** Authenticated  
**Description:** Mark all notifications as read

**Response:** `200 OK`

#### 5. Mark Multiple as Read
**Endpoint:** `POST /api/notifications/mark_multiple_as_read/`  
**Permission:** Authenticated  
**Description:** Mark multiple notifications as read

**Request Body:**
```json
{
  "notification_ids": [1, 2, 3]
}
```

**Response:** `200 OK`

---

## Application Flow

### 1. User Registration & Authentication Flow
```
1. User registers → POST /api/auth/users/
2. User logs in → POST /api/auth/jwt/create/
3. Receive JWT tokens (access & refresh)
4. Use access token in Authorization header for subsequent requests
5. Refresh token when expired → POST /api/auth/jwt/refresh/
```

### 2. Attendance Tracking Flow
```
1. User joins/creates a group → POST /api/groups/group/
2. User records arrival time → POST /api/attendances/attendance/
   {
     "group": 1,
     "date": "2024-10-20",
     "arrival_time": "09:00:00"
   }
3. User records exit time → POST /api/attendances/attendance/
   {
     "group": 1,
     "date": "2024-10-20",
     "exit_time": "17:30:00"
   }
4. System automatically updates existing record with exit time
5. User views attendance history → GET /api/attendances/attendance/
```

### 3. Attendance Request Flow
```
1. User creates modification request → POST /api/attendances/attendance-requests/
   {
     "group": 1,
     "attendance_id": 5,
     "requested_arrival_time": "09:00:00",
     "requested_exit_time": "17:00:00",
     "reason": "Forgot to clock in"
   }
2. Admin views pending requests → GET /api/attendances/attendance-requests/
   Headers: { groupId: 1, showAll: true }
3. Admin approves/rejects → PUT /api/attendances/attendance-requests/{id}/
   { "status": "approved" }
4. System updates attendance record automatically
5. User receives notification
```

### 4. Task Management Flow
```
1. User connects Google Tasks (optional) → GET /api/tasks/google-connect/
2. User authorizes Google → Follow auth_url
3. System receives callback → GET /api/tasks/google/oauth2callback/
4. Store credentials → POST /api/tasks/store-google-credentials/
5. Create task → POST /api/tasks/add/
   {
     "title": "Complete documentation",
     "due_date": "2024-10-25T17:00:00Z",
     "group_id": 1,
     "sync_with_google": true
   }
6. Task syncs to Google Tasks automatically
7. Update task completion → PATCH /api/tasks/{id}/complete/
   { "is_complete": true }
8. Changes sync back to Google Tasks
```

### 5. Group Management Flow
```
1. User creates group → POST /api/groups/group/
   { "name": "Dev Team", "description": "..." }
2. Creator becomes admin automatically
3. Admin adds members → POST /api/groups/group-memberships/
   {
     "group": 1,
     "users": [
       { "id": 2, "role": "member" },
       { "id": 3, "role": "admin" }
     ]
   }
4. Members can view group details → GET /api/groups/{id}/details/
5. Admin can update/delete group → PUT/DELETE /api/groups/group/{id}/
```

### 6. Reporting Flow
```
1. User selects month and group
2. Request monthly report → GET /api/reports/monthly/
   Headers: { groupId: 1, selectedmonth: "2024-10" }
3. View statistics (hours, days, overtime)
4. Admin requests detailed report → GET /api/reports/users-attendance/
   Headers: { groupId: 1, selectedmonth: "2024-10", userIds: "1,2,3" }
5. Download Excel file from returned URL
```

### 7. Dashboard Flow
```
1. User logs in
2. Dashboard loads overview → GET /api/dashboard/overview/
3. View today's attendance status
4. Check pending tasks and requests
5. View analytics and trends
6. Quick actions available for common operations
```

### 8. Notification Flow
```
1. System creates notification on events:
   - Task assignment
   - Attendance request approval/rejection
   - Group membership changes
2. User receives real-time notification
3. User views notifications → GET /api/notifications/
4. User marks as read → POST /api/notifications/{id}/mark_as_read/
5. User can view all notifications → GET /api/notifications/all_notifications/
```

---

## Key Features

### 1. Attendance Management
- **Clock In/Out**: Users can record arrival and exit times
- **Multiple Records**: Support for multiple attendance records per day
- **Automatic Exit Time**: System finds incomplete records and updates with exit time
- **Jalali Calendar Support**: Supports both Gregorian and Jalali date formats
- **Group-based Tracking**: Attendance tracked per group

### 2. Attendance Requests
- **Modification Requests**: Users can request changes to attendance records
- **Approval Workflow**: Admins can approve/reject requests
- **Automatic Updates**: Approved requests automatically update attendance
- **Audit Trail**: Original times preserved for reference
- **Notifications**: Users notified of request status changes

### 3. Task Management
- **Google Tasks Integration**: Sync tasks with Google Tasks
- **Group Tasks**: Assign tasks to specific groups
- **Due Date Tracking**: Track task deadlines
- **Completion Status**: Mark tasks as complete/incomplete
- **Automatic Sync**: Changes sync bidirectionally with Google Tasks

### 4. Group Management
- **Role-based Access**: Admin and member roles
- **Restricted Groups**: Special groups (like timewave_group) cannot be modified
- **Member Management**: Add/remove members with different roles
- **Group Settings**: Configure privacy and notification settings

### 5. Reporting & Analytics
- **Monthly Reports**: Comprehensive monthly attendance statistics
- **Excel Export**: Download detailed reports in Excel format
- **Overtime Calculation**: Automatic overtime tracking (>7 hours/day)
- **Weekend Handling**: Thursday and Friday treated as overtime
- **Multi-user Reports**: Generate reports for multiple users

### 6. Dashboard & Analytics
- **Overview Dashboard**: Comprehensive view of attendance and tasks
- **Attendance Analytics**: Trends, patterns, and statistics
- **Task Analytics**: Completion rates, priority distribution
- **Performance Metrics**: Productivity scores and efficiency metrics
- **Real-time Updates**: Current status and pending items

### 7. Profile Management
- **User Profiles**: Customizable user profiles
- **Profile Pictures**: Upload and manage profile images
- **User Information**: Bio, contact details, and preferences
- **Permission Management**: View user permissions and roles

### 8. Notifications
- **Event-based Notifications**: Automatic notifications for key events
- **Read/Unread Status**: Track notification status
- **Bulk Operations**: Mark multiple notifications as read
- **Notification Types**: Task assignments, request approvals, etc.

---

## Error Responses

### Common Error Codes

#### 400 Bad Request
```json
{
  "detail": "Invalid date format"
}
```

#### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

#### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

#### 404 Not Found
```json
{
  "detail": "Not found."
}
```

#### 500 Internal Server Error
```json
{
  "detail": "An error occurred while processing your request."
}
```

---

## Special Headers

### Custom Headers Used

1. **groupId**: Filter or specify group context
   ```
   groupId: 1
   ```

2. **selectedmonth**: Specify month for filtering (supports Jalali)
   ```
   selectedmonth: 2024-10
   selectedmonth: j1403-07
   ```

3. **showAll**: Admin flag to view all group data
   ```
   showAll: true
   ```

4. **userIds**: Comma-separated user IDs for reports
   ```
   userIds: 1,2,3
   ```

---

## Date Format Support

### Gregorian Format
```
Date: YYYY-MM-DD (e.g., 2024-10-20)
Month: YYYY-MM (e.g., 2024-10)
DateTime: YYYY-MM-DDTHH:MM:SSZ (e.g., 2024-10-20T10:00:00Z)
```

### Jalali (Persian) Format
```
Date: jYYYY-MM-DD (e.g., j1403-07-28)
Month: jYYYY-MM (e.g., j1403-07)
```

---

## Permission Levels

### User Roles

1. **Regular User**
   - View own attendance and tasks
   - Create attendance records
   - Submit attendance requests
   - Manage own tasks
   - View group information

2. **Group Admin**
   - All regular user permissions
   - Approve/reject attendance requests
   - Add/remove group members
   - Update group information
   - View all group member data
   - Generate group reports

3. **Superuser**
   - All permissions
   - Access to admin panel
   - System-wide configuration

---

## Rate Limiting

Currently, no rate limiting is implemented. For production use, consider implementing rate limiting using Django REST Framework throttling.

---

## CORS Configuration

The API allows CORS from:
- `http://localhost:3000`
- `http://127.0.0.1:3000`

Custom headers allowed:
- `groupid`
- `selectedmonth`
- `showall`
- `created_at`

---

## Database Models

### Core Models

1. **User** (Django built-in)
   - username, email, password
   - first_name, last_name
   - is_staff, is_superuser

2. **Profile**
   - user (OneToOne)
   - profile_picture
   - bio, phone

3. **Group**
   - name, description
   - created_at, updated_at
   - settings (is_private, allow_invites, notifications)

4. **GroupMembership**
   - user, group
   - role (admin/member)
   - created_at

5. **Attendance**
   - user, group
   - date, arrival_time, exit_time
   - status (present/absent/half_day)

6. **AttendanceRequest**
   - user, group
   - created_at, reviewed_at
   - status (pending/approved/rejected)
   - requested_arrival_time, requested_exit_time
   - original_in, original_out
   - attendance (ForeignKey)
   - reason

7. **Task**
   - title, due_date
   - created_by, assigned_to
   - group
   - is_complete, completed_at
   - google_task_id
   - created_at, updated_at

8. **GoogleCredentials**
   - user (OneToOne)
   - access_token, refresh_token
   - token_expiry

9. **Notification**
   - sender, recipient
   - notification_type
   - message
   - is_read
   - created_at
   - related_object_id, related_object_type

---

## Environment Variables

```env
# Django Settings
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True

# Database
POSTGRES_DB=timewave
POSTGRES_USER=timewave
POSTGRES_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/tasks/google/oauth2callback/
```

---

## Testing the API

### Using cURL

#### Login Example
```bash
curl -X POST http://localhost:8000/api/auth/jwt/create/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

#### Create Attendance Example
```bash
curl -X POST http://localhost:8000/api/attendances/attendance/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "group": 1,
    "date": "2024-10-20",
    "arrival_time": "09:00:00"
  }'
```

### Using Postman

1. **Set up environment variables:**
   - `base_url`: `http://localhost:8000/api`
   - `access_token`: Your JWT token

2. **Configure Authorization:**
   - Type: Bearer Token
   - Token: `{{access_token}}`

3. **Add custom headers as needed:**
   - `groupId`, `selectedmonth`, etc.

---

## Best Practices

### 1. Authentication
- Always store tokens securely (not in localStorage for production)
- Implement token refresh logic before expiration
- Handle 401 errors by redirecting to login

### 2. Error Handling
- Always check response status codes
- Display user-friendly error messages
- Log errors for debugging

### 3. Date Handling
- Use ISO 8601 format for dates
- Support both Gregorian and Jalali calendars
- Handle timezone conversions properly

### 4. Performance
- Use pagination for large datasets
- Cache frequently accessed data
- Minimize API calls by batching requests

### 5. Security
- Never expose sensitive credentials
- Validate all user inputs
- Use HTTPS in production
- Implement rate limiting

---

## Troubleshooting

### Common Issues

#### 1. Authentication Failed
**Problem:** 401 Unauthorized  
**Solution:** 
- Check if token is valid and not expired
- Ensure Authorization header is properly formatted
- Refresh token if expired

#### 2. Attendance Record Not Created
**Problem:** Exit time not updating existing record  
**Solution:**
- Ensure date matches existing record
- Check if there's an incomplete record for the day
- Verify group membership

#### 3. Google Tasks Sync Failed
**Problem:** Task created but not synced  
**Solution:**
- Check if Google credentials are stored
- Verify OAuth tokens are not expired
- Ensure Google Tasks API is enabled

#### 4. Permission Denied
**Problem:** 403 Forbidden  
**Solution:**
- Verify user has required role (admin/member)
- Check group membership
- Ensure not trying to modify restricted groups

#### 5. Report Generation Failed
**Problem:** Empty or incorrect report data  
**Solution:**
- Verify date format (YYYY-MM)
- Check if user has attendance records for the period
- Ensure group membership is active

---

## API Versioning

Currently, the API does not use versioning. All endpoints are under `/api/` prefix. Future versions may introduce versioning like `/api/v1/`, `/api/v2/`.

---

## Changelog

### Version 1.0 (Current)
- Initial release
- User authentication with JWT
- Attendance tracking and requests
- Task management with Google Tasks integration
- Group management with role-based access
- Dashboard and analytics
- Reporting with Excel export
- Profile management
- Notification system
- Jalali calendar support

---

## Support & Contact

For issues, questions, or contributions:
- Check the documentation thoroughly
- Review error messages and logs
- Ensure all dependencies are installed
- Verify environment variables are set correctly

---

## License

[Add your license information here]

---

## Appendix

### A. Notification Types

- `task_assignment`: User assigned to a task
- `att_req_approved`: Attendance request approved
- `att_req_rejected`: Attendance request rejected
- `group_membership`: Added to a group
- `task_completed`: Task marked as complete

### B. Attendance Status Values

- `present`: User was present
- `absent`: User was absent
- `half_day`: User worked less than threshold hours

### C. Task Priority Values

- `high`: High priority
- `medium`: Medium priority
- `low`: Low priority

### D. Group Roles

- `admin`: Full group management permissions
- `member`: Basic group access permissions

---

**Document Version:** 1.0  
**Last Updated:** October 25, 2024  
**API Version:** 1.0
