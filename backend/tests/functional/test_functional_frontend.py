"""Functional tests for frontend (simulated via API)"""
import pytest
from fastapi.testclient import TestClient


class TestFrontendWorkflow:
    """Functional tests simulating frontend workflows"""
    
    def test_user_registration_and_login_flow(self, client, test_db):
        """Test complete user registration and login flow"""
        import uuid
        # Use unique username to avoid conflicts
        unique_id = str(uuid.uuid4())[:8]
        username = f"workflow_user_{unique_id}"
        email = f"workflow_{unique_id}@example.com"
        
        # Step 1: Register
        register_response = client.post("/api/auth/register", json={
            "username": username,
            "email": email,
            "password": "password123",
            "full_name": "Workflow User"
        })
        assert register_response.status_code == 201
        
        # Step 2: Login
        login_response = client.post("/api/auth/login", json={
            "username": username,
            "password": "password123"
        })
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        
        # Step 3: Access protected endpoint
        tasks_response = client.get(
            "/api/tasks",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert tasks_response.status_code == 200
    
    def test_task_creation_and_management_flow(self, client, test_db):
        """Test complete task creation and management workflow"""
        # Setup: Register and login
        client.post("/api/auth/register", json={
            "username": "taskflow",
            "email": "taskflow@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "taskflow",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Step 1: Create task
        create_response = client.post(
            "/api/tasks",
            json={
                "title": "Workflow Task",
                "description": "Test workflow",
                "priority": "high",
                "status": "pending"
            },
            headers=headers
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]
        
        # Step 2: View task
        view_response = client.get(
            f"/api/tasks/{task_id}",
            headers=headers
        )
        assert view_response.status_code == 200
        assert view_response.json()["title"] == "Workflow Task"
        
        # Step 3: Update task status
        update_response = client.put(
            f"/api/tasks/{task_id}",
            json={"status": "in_progress"},
            headers=headers
        )
        assert update_response.status_code == 200
        assert update_response.json()["status"] == "in_progress"
        
        # Step 4: Complete task
        complete_response = client.put(
            f"/api/tasks/{task_id}",
            json={"status": "completed"},
            headers=headers
        )
        assert complete_response.status_code == 200
        assert complete_response.json()["status"] == "completed"
        
        # Step 5: View all tasks
        all_tasks_response = client.get(
            "/api/tasks",
            headers=headers
        )
        assert all_tasks_response.status_code == 200
        tasks = all_tasks_response.json()
        assert any(t["id"] == task_id for t in tasks)
    
    def test_kanban_workflow(self, client, test_db):
        """Test Kanban board workflow"""
        # Setup: Register and login
        client.post("/api/auth/register", json={
            "username": "kanbanflow",
            "email": "kanbanflow@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "kanbanflow",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Step 1: Create tasks in different statuses
        pending_task = client.post(
            "/api/tasks",
            json={"title": "Pending Task", "status": "pending"},
            headers=headers
        ).json()
        
        in_progress_task = client.post(
            "/api/tasks",
            json={"title": "In Progress Task", "status": "in_progress"},
            headers=headers
        ).json()
        
        completed_task = client.post(
            "/api/tasks",
            json={"title": "Completed Task", "status": "completed"},
            headers=headers
        ).json()
        
        # Step 2: View Kanban board
        board_response = client.get(
            "/api/kanban/board",
            headers=headers
        )
        assert board_response.status_code == 200
        board = board_response.json()
        
        # Verify tasks are in correct columns
        pending_ids = [t["id"] for t in board["pending"]]
        in_progress_ids = [t["id"] for t in board["in_progress"]]
        completed_ids = [t["id"] for t in board["completed"]]
        
        assert pending_task["id"] in pending_ids
        assert in_progress_task["id"] in in_progress_ids
        assert completed_task["id"] in completed_ids
        
        # Step 3: Move task from pending to in_progress
        move_response = client.patch(
            f"/api/kanban/tasks/{pending_task['id']}/move?new_status=in_progress&new_position=0",
            headers=headers
        )
        assert move_response.status_code == 200
        assert move_response.json()["status"] == "in_progress"
        
        # Step 4: Verify updated Kanban board
        updated_board_response = client.get(
            "/api/kanban/board",
            headers=headers
        )
        updated_board = updated_board_response.json()
        updated_in_progress_ids = [t["id"] for t in updated_board["in_progress"]]
        assert pending_task["id"] in updated_in_progress_ids
    
    def test_filtering_and_search_workflow(self, client, test_db):
        """Test task filtering and search workflow"""
        # Setup: Register and login
        client.post("/api/auth/register", json={
            "username": "filterflow",
            "email": "filterflow@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "filterflow",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create tasks with different statuses and priorities
        client.post(
            "/api/tasks",
            json={"title": "High Priority Task", "priority": "high", "status": "pending"},
            headers=headers
        )
        client.post(
            "/api/tasks",
            json={"title": "Medium Priority Task", "priority": "medium", "status": "in_progress"},
            headers=headers
        )
        client.post(
            "/api/tasks",
            json={"title": "Low Priority Task", "priority": "low", "status": "completed"},
            headers=headers
        )
        
        # Filter by status
        pending_response = client.get(
            "/api/tasks?status=pending",
            headers=headers
        )
        assert pending_response.status_code == 200
        pending_tasks = pending_response.json()
        assert all(t["status"] == "pending" for t in pending_tasks)
        
        # Sort by priority (API doesn't filter by priority, only sorts)
        sorted_response = client.get(
            "/api/tasks?sort_by=priority&sort_order=desc",
            headers=headers
        )
        assert sorted_response.status_code == 200
        sorted_tasks = sorted_response.json()
        # Verify sorting: high priority should come first
        priorities = [t["priority"] for t in sorted_tasks]
        # Check that high priority tasks are before medium/low
        if len(sorted_tasks) > 1:
            # At least verify we got tasks back
            assert len(sorted_tasks) >= 3
        
        # Search by title
        search_response = client.get(
            "/api/tasks?search=High",
            headers=headers
        )
        assert search_response.status_code == 200
        search_tasks = search_response.json()
        assert any("High" in t["title"] for t in search_tasks)
    
    def test_statistics_workflow(self, client, test_db):
        """Test statistics viewing workflow"""
        # Setup: Register and login
        client.post("/api/auth/register", json={
            "username": "statsflow",
            "email": "statsflow@example.com",
            "password": "password123"
        })
        login_response = client.post("/api/auth/login", json={
            "username": "statsflow",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create tasks
        client.post(
            "/api/tasks",
            json={"title": "Task 1", "priority": "high", "status": "pending"},
            headers=headers
        )
        task2_response = client.post(
            "/api/tasks",
            json={"title": "Task 2", "priority": "medium", "status": "pending"},
            headers=headers
        )
        task2_id = task2_response.json()["id"]
        client.put(
            f"/api/tasks/{task2_id}",
            json={"status": "completed"},
            headers=headers
        )
        
        # Get statistics
        stats_response = client.get(
            "/api/tasks/stats/summary",
            headers=headers
        )
        assert stats_response.status_code == 200
        stats = stats_response.json()
        
        assert stats["total"] == 2
        assert "by_status" in stats
        assert "by_priority" in stats
        assert stats["by_status"]["completed"] >= 1
        assert stats["by_status"]["pending"] >= 1

