"""
API Client for TimeWave API
"""

import requests
import logging
from typing import Optional, Dict, Any
from config import ENDPOINTS

logger = logging.getLogger(__name__)


class APIClient:
    """Client for interacting with TimeWave API"""
    
    def __init__(self, access_token: Optional[str] = None):
        self.access_token = access_token
        self.headers = {'Content-Type': 'application/json'}
        if access_token:
            self.headers['Authorization'] = f'Bearer {access_token}'
    
    def _make_request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request with error handling"""
        try:
            # Merge headers if provided in kwargs
            headers = self.headers.copy()
            if 'headers' in kwargs:
                custom_headers = kwargs.pop('headers')
                headers.update(custom_headers)
            
            # If sending form data (not JSON), remove Content-Type to let requests handle it
            if 'data' in kwargs and 'json' not in kwargs:
                headers.pop('Content-Type', None)
            
            logger.debug(f"{method} {url}")
            logger.debug(f"Headers: {headers}")
            logger.debug(f"Kwargs: {kwargs}")
            
            response = requests.request(method, url, headers=headers, **kwargs)
            response.raise_for_status()
            return {'success': True, 'data': response.json() if response.content else {}}
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP Error: {e}")
            # Try to parse JSON error response
            try:
                if e.response.content:
                    error_data = e.response.json()
                    # Handle different error response formats
                    if isinstance(error_data, dict):
                        # Try common error field names
                        error_msg = (
                            error_data.get('detail') or 
                            error_data.get('error') or 
                            error_data.get('message') or
                            str(error_data)
                        )
                        # If error_data contains field-specific errors
                        if not isinstance(error_msg, str):
                            # Flatten field errors
                            errors = []
                            for key, value in error_data.items():
                                if isinstance(value, list):
                                    errors.append(f"{key}: {', '.join(str(v) for v in value)}")
                                else:
                                    errors.append(f"{key}: {value}")
                            error_msg = '; '.join(errors) if errors else str(error_data)
                    else:
                        error_msg = str(error_data)
                else:
                    error_msg = f"{e.response.status_code} {e.response.reason}"
            except:
                # If JSON parsing fails, use status code and reason
                error_msg = f"{e.response.status_code} {e.response.reason}"
            return {'success': False, 'error': error_msg, 'status_code': e.response.status_code}
        except requests.exceptions.RequestException as e:
            logger.error(f"Request Error: {e}")
            return {'success': False, 'error': f"Connection error: {str(e)}"}
        except Exception as e:
            logger.error(f"Unexpected Error: {e}")
            return {'success': False, 'error': str(e)}
    
    # Authentication
    def register(self, email: str, username: str, password: str, 
                 first_name: str, last_name: str) -> Dict[str, Any]:
        """Register new user"""
        data = {
            'email': email,
            'username': username,
            'password': password,
            're_password': password,
            'first_name': first_name,
            'last_name': last_name
        }
        return self._make_request('POST', ENDPOINTS['register'], json=data)
    
    def login(self, email: str, password: str) -> Dict[str, Any]:
        """Login and get JWT tokens"""
        # API requires 'username' field (can be email or username)
        data = {'username': email, 'password': password}
        return self._make_request('POST', ENDPOINTS['login'], json=data)
    
    def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """Refresh access token"""
        data = {'refresh': refresh_token}
        return self._make_request('POST', ENDPOINTS['refresh'], json=data)
    
    # Attendance
    def get_attendance(self, group_id: Optional[int] = None, 
                       month: Optional[str] = None) -> Dict[str, Any]:
        """Get attendance records"""
        headers = self.headers.copy()
        if group_id:
            headers['groupId'] = str(group_id)
        if month:
            headers['selectedmonth'] = month
        return self._make_request('GET', ENDPOINTS['attendance_list'], headers=headers)
    
    def get_attendance_detail(self, group_id: int, date: str) -> Dict[str, Any]:
        """Get detailed attendance for specific date"""
        headers = self.headers.copy()
        headers['groupId'] = str(group_id)
        headers['selectedmonth'] = date[:7]  # Extract YYYY-MM from date
        
        params = {
            'daily_detail': 'true',
            'date': date
        }
        return self._make_request('GET', ENDPOINTS['attendance_list'], headers=headers, params=params)
    
    def delete_attendance(self, record_id: int, group_id: int, month: str) -> Dict[str, Any]:
        """Delete an attendance record"""
        headers = self.headers.copy()
        headers['groupId'] = str(group_id)
        headers['selectedmonth'] = month
        
        url = f"{ENDPOINTS['attendance_list']}{record_id}/"
        return self._make_request('DELETE', url, headers=headers)
    
    def clock_in(self, group_id: int, date: str, time: str) -> Dict[str, Any]:
        """Clock in"""
        data = {
            'group': group_id,
            'date': date,
            'arrival_time': time,
            'created_at': date
        }
        return self._make_request('POST', ENDPOINTS['attendance_create'], json=data)
    
    def clock_out(self, group_id: int, date: str, time: str) -> Dict[str, Any]:
        """Clock out"""
        data = {
            'group': group_id,
            'date': date,
            'exit_time': time
        }
        return self._make_request('POST', ENDPOINTS['attendance_create'], json=data)
    
    def create_attendance_request(self, group_id: int, attendance_id: Optional[int],
                                  arrival_time: Optional[str], exit_time: Optional[str], 
                                  reason: str, date: str) -> Dict[str, Any]:
        """Create attendance modification request"""
        # API expects form data, not JSON
        data = {
            'group': str(group_id),
            'reason': reason,
            'created_at': date
        }
        
        # Only add times if they are provided (not None)
        if arrival_time:
            data['requested_arrival_time'] = arrival_time
        if exit_time:
            data['requested_exit_time'] = exit_time
        
        # Only add attendance_id if it exists (for modifying existing records)
        if attendance_id is not None:
            data['attendance_id'] = str(attendance_id)
        
        logger.info("=" * 60)
        logger.info("📤 API CLIENT - Creating Attendance Request")
        logger.info("=" * 60)
        logger.info(f"Endpoint: {ENDPOINTS['attendance_requests']}")
        logger.info(f"Form data: {data}")
        logger.info(f"Content-Type: form-data (not JSON)")
        logger.info("=" * 60)
        
        # Send as form data instead of JSON
        result = self._make_request('POST', ENDPOINTS['attendance_requests'], data=data)
        
        logger.info("=" * 60)
        logger.info("📨 API CLIENT - Response Received")
        logger.info("=" * 60)
        logger.info(f"Success: {result.get('success')}")
        logger.info(f"Data: {result.get('data')}")
        logger.info(f"Error: {result.get('error')}")
        logger.info("=" * 60)
        
        return result
    
    def get_attendance_requests(self, group_id: Optional[int] = None,
                               show_all: bool = False) -> Dict[str, Any]:
        """Get attendance requests"""
        headers = self.headers.copy()
        if group_id:
            headers['groupId'] = str(group_id)
        if show_all:
            headers['showAll'] = 'true'
        return self._make_request('GET', ENDPOINTS['attendance_requests'], headers=headers)
    
    # Groups
    def get_groups(self) -> Dict[str, Any]:
        """Get user's groups"""
        return self._make_request('GET', ENDPOINTS['groups'])
    
    def create_group(self, name: str, description: str) -> Dict[str, Any]:
        """Create new group"""
        data = {'name': name, 'description': description}
        return self._make_request('POST', ENDPOINTS['groups'], json=data)
    
    def get_group_details(self, group_id: int) -> Dict[str, Any]:
        """Get group details"""
        url = ENDPOINTS['group_details'].format(id=group_id)
        return self._make_request('GET', url)
    
    # Tasks
    def get_tasks(self, group_id: Optional[int] = None) -> Dict[str, Any]:
        """Get tasks"""
        params = {}
        if group_id:
            params['group_id'] = group_id
        return self._make_request('GET', ENDPOINTS['tasks_list'], params=params)
    
    def create_task(self, title: str, due_date: str, group_id: int,
                    sync_google: bool = False) -> Dict[str, Any]:
        """Create new task"""
        data = {
            'title': title,
            'due_date': due_date,
            'group_id': group_id,
            'sync_with_google': sync_google
        }
        return self._make_request('POST', ENDPOINTS['tasks_create'], json=data)
    
    def toggle_task_completion(self, task_id: int, is_complete: bool) -> Dict[str, Any]:
        """Toggle task completion status"""
        url = ENDPOINTS['tasks_complete'].format(id=task_id)
        data = {'is_complete': is_complete}
        return self._make_request('PATCH', url, json=data)
    
    # Dashboard
    def get_dashboard(self) -> Dict[str, Any]:
        """Get dashboard overview"""
        return self._make_request('GET', ENDPOINTS['dashboard'])
    
    # Reports
    def get_monthly_report(self, group_id: int, month: str) -> Dict[str, Any]:
        """Get monthly attendance report"""
        headers = self.headers.copy()
        headers['groupId'] = str(group_id)
        headers['selectedmonth'] = month
        return self._make_request('GET', ENDPOINTS['monthly_report'], headers=headers)
    
    # Profile
    def get_profile(self) -> Dict[str, Any]:
        """Get user profile"""
        return self._make_request('GET', ENDPOINTS['profile'])
    
    # Notifications
    def get_notifications(self) -> Dict[str, Any]:
        """Get unread notifications"""
        return self._make_request('GET', ENDPOINTS['notifications'])
