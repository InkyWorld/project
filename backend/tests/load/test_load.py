"""Load testing with Locust
   
   To run:
   1. Install: pip install locust (or: poetry add --group dev locust)
   2. Start server: cd backend && poetry run uvicorn app.main:app --reload
   3. Run (ВАЖЛИВО: з директорії backend!):
      cd backend
      locust -f tests/load/test_load.py --host=http://localhost:8000
   4. Open: http://localhost:8089
   
   Headless mode (для великого навантаження):
   cd backend
   locust -f tests/load/test_load.py --host=http://localhost:8000 \
     --headless -u 1000 -r 100 -t 10m --html=load_test_report.html
"""

from locust import HttpUser, task, between
import random
import string


def random_string(length=10):
    """Generate random string"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


class TaskManagerUser(HttpUser):
    """Simulated user for load testing"""
    wait_time = between(1, 3)  # Wait 1-3 seconds between tasks
    
    def on_start(self):
        """Called when a user starts - register and login"""
        self.username = f"loadtest_{random_string()}"
        self.email = f"{self.username}@example.com"
        self.password = "password123"
        
        # Register
        response = self.client.post("/api/auth/register", json={
            "username": self.username,
            "email": self.email,
            "password": self.password,
            "full_name": "Load Test User"
        })
        
        if response.status_code == 201:
            # Login
            login_response = self.client.post("/api/auth/login", json={
                "username": self.username,
                "password": self.password
            })
            
            if login_response.status_code == 200:
                self.token = login_response.json()["access_token"]
                self.headers = {"Authorization": f"Bearer {self.token}"}
            else:
                self.token = None
                self.headers = {}
        else:
            self.token = None
            self.headers = {}
    
    @task(3)
    def view_tasks(self):
        """View list of tasks (most common operation)"""
        if self.token:
            self.client.get("/api/tasks", headers=self.headers)
    
    @task(2)
    def create_task(self):
        """Create a new task"""
        if self.token:
            self.client.post("/api/tasks", json={
                "title": f"Load Test Task {random_string()}",
                "description": "Load test description",
                "priority": random.choice(["low", "medium", "high"]),
                "status": "pending"
            }, headers=self.headers)
    
    @task(1)
    def view_kanban_board(self):
        """View Kanban board"""
        if self.token:
            self.client.get("/api/kanban/board", headers=self.headers)
    
    @task(1)
    def get_statistics(self):
        """Get task statistics"""
        if self.token:
            self.client.get("/api/tasks/stats/summary", headers=self.headers)
    
    @task(1)
    def view_health(self):
        """View health check (no auth required)"""
        self.client.get("/health")


# Configuration for load testing scenarios
class QuickTestUser(TaskManagerUser):
    """Quick test user with shorter wait times"""
    wait_time = between(0.5, 1.5)


class StressTestUser(TaskManagerUser):
    """Stress test user with very short wait times"""
    wait_time = between(0.1, 0.5)

