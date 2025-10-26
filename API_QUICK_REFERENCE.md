# TimeWave API Quick Reference

## Base URL
```
http://localhost:8000/api
```

## Authentication
All protected endpoints require JWT token in header:
```
Authorization: Bearer <access_token>
```

---

## Quick Endpoint Reference

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/users/` | Register new user |
| POST | `/auth/jwt/create/` | Login (get tokens) |
| POST | `/auth/jwt/refresh/` | Refresh access token |

### Attendance
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/attendances/attendance/` | List attendance records |
| POST | `/attendances/attendance/` | Create attendance record |
| GET | `/attendances/attendance/{id}/` | Get attendance by ID |
| PUT | `/attendances/attendance/{id}/` | Update attendance by ID |
| DELETE | `/attendances/attendance/{id}/` | Delete attendance by ID |

### Attendance Requests
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/attendances/attendance-requests/` | List requests |
| POST | `/attendances/attendance-requests/` | Create request |
| GET | `/attendances/attendance-requests/{id}/` | Get request by ID |
| PUT | `/attendances/attendance-requests/{id}/` | Approve/Reject by ID |

### Groups
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/groups/group/` | List user's groups |
| POST | `/groups/group/` | Create group |
| GET | `/groups/{id}/details/` | Get group details |
| PUT | `/groups/group/{id}/` | Update group |
| DELETE | `/groups/group/{id}/` | Delete group |
| POST | `/groups/group-memberships/` | Add members |

### Tasks
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tasks/add/` | Create task |
| GET | `/tasks/list/` | List tasks |
| GET | `/tasks/{id}/` | Get task details |
| PUT | `/tasks/{id}/` | Update task |
| PATCH | `/tasks/{id}/complete/` | Toggle completion |
| DELETE | `/tasks/{id}/` | Delete task |
| GET | `/tasks/google-connect/` | Get Google auth URL |
| POST | `/tasks/store-google-credentials/` | Store Google tokens |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/overview/` | Full dashboard data |
| GET | `/dashboard/attendance/summary/` | Attendance summary |
| GET | `/dashboard/attendance/trends/` | Attendance trends |
| GET | `/dashboard/tasks/summary/` | Task statistics |
| GET | `/dashboard/tasks/upcoming/` | Upcoming tasks |
| GET | `/dashboard/tasks/overdue/` | Overdue tasks |

### Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/reports/monthly/` | Monthly attendance report |
| GET | `/reports/users-attendance/` | Detailed report + Excel |

### Profile
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/profiles/me/` | Get current user profile |
| PUT | `/profiles/me/` | Update profile |

### Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/notifications/` | List unread notifications |
| GET | `/notifications/all_notifications/` | List all notifications |
| POST | `/notifications/{id}/mark_as_read/` | Mark one as read |
| POST | `/notifications/mark_all_as_read/` | Mark all as read |
| POST | `/notifications/mark_multiple_as_read/` | Mark multiple as read |

---

## Common Request Examples

### Login
```bash
curl -X POST http://localhost:8000/api/auth/jwt/create/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"pass123"}'
```

### Clock In
```bash
curl -X POST http://localhost:8000/api/attendances/attendance/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"group":1,"date":"2024-10-20","arrival_time":"09:00:00"}'
```

### Clock Out
```bash
curl -X POST http://localhost:8000/api/attendances/attendance/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"group":1,"date":"2024-10-20","exit_time":"17:30:00"}'
```

### Delete Attendance
```bash
curl -X DELETE http://localhost:8000/api/attendances/attendance/123/ \
  -H "Authorization: Bearer TOKEN"
```

### Approve Attendance Request
```bash
curl -X PUT http://localhost:8000/api/attendances/attendance-requests/45/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"approved"}'
```

### Create Task
```bash
curl -X POST http://localhost:8000/api/tasks/add/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Task","due_date":"2024-10-25T17:00:00Z","group_id":1}'
```

### Get Monthly Report
```bash
curl -X GET http://localhost:8000/api/reports/monthly/ \
  -H "Authorization: Bearer TOKEN" \
  -H "groupId: 1" \
  -H "selectedmonth: 2024-10"
```

---

## Custom Headers

| Header | Usage | Example |
|--------|-------|---------|
| `groupId` | Filter by group | `groupId: 1` |
| `selectedmonth` | Filter by month | `selectedmonth: 2024-10` |
| `showAll` | Admin view all | `showAll: true` |
| `userIds` | Multiple users | `userIds: 1,2,3` |

---

## Response Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 204 | No Content (deleted) |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Server Error |

---

## Date Formats

**Gregorian:**
- Date: `YYYY-MM-DD` (e.g., `2024-10-20`)
- Month: `YYYY-MM` (e.g., `2024-10`)
- DateTime: `YYYY-MM-DDTHH:MM:SSZ` (e.g., `2024-10-20T10:00:00Z`)

**Jalali:**
- Date: `jYYYY-MM-DD` (e.g., `j1403-07-28`)
- Month: `jYYYY-MM` (e.g., `j1403-07`)

---

## Permission Levels

| Role | Permissions |
|------|-------------|
| **User** | Own attendance, tasks, profile |
| **Group Admin** | + Approve requests, manage members, reports |
| **Superuser** | All permissions |

---

## Key Features Checklist

- ✅ JWT Authentication
- ✅ Attendance Tracking (Clock In/Out)
- ✅ Attendance Modification Requests
- ✅ Task Management
- ✅ Google Tasks Integration
- ✅ Group Management (Admin/Member roles)
- ✅ Monthly Reports with Excel Export
- ✅ Dashboard & Analytics
- ✅ Notifications
- ✅ Profile Management
- ✅ Jalali Calendar Support
- ✅ Overtime Calculation

---

**Version:** 1.0  
**Last Updated:** October 25, 2024
