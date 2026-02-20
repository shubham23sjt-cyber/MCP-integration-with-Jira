#!/usr/bin/env python3
"""
Jira MCP Server - Model Context Protocol server for Jira integration.

This server provides tools for interacting with Jira through natural language,
enabling operations like fetching issues, searching, creating issues, and more.
"""

import os
import json
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime

import httpx
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator, ConfigDict


# ============================================================================
# Configuration and Constants
# ============================================================================

# Environment variables for Jira connection
JIRA_URL = os.getenv()
JIRA_EMAIL = os.getenv()
JIRA_API_TOKEN = os.getenv()

# HTTP client timeout
DEFAULT_TIMEOUT = 30.0

# Initialize FastMCP server
mcp = FastMCP("jira_mcp")


# ============================================================================
# Enums and Models
# ============================================================================

class ResponseFormat(str, Enum):
    """Output format for tool responses."""
    MARKDOWN = "markdown"
    JSON = "json"


class IssueType(str, Enum):
    """Common Jira issue types."""
    BUG = "Bug"
    TASK = "Task"
    STORY = "Story"
    EPIC = "Epic"
    SUBTASK = "Sub-task"


class IssueStatus(str, Enum):
    """Common Jira issue statuses."""
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    DONE = "Done"
    BLOCKED = "Blocked"
    IN_REVIEW = "In Review"


# ============================================================================
# Pydantic Input Models
# ============================================================================

class GetMyIssuesInput(BaseModel):
    """Input model for fetching current user's assigned issues."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    status: Optional[str] = Field(
        default=None,
        description="Filter by status (e.g., 'To Do', 'In Progress', 'Done'). Leave empty for all statuses.",
        max_length=100
    )
    limit: Optional[int] = Field(
        default=20,
        description="Maximum number of issues to return",
        ge=1,
        le=100
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable"
    )


class GetIssueInput(BaseModel):
    """Input model for fetching a specific issue."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    issue_key: str = Field(
        ...,
        description="Issue key (e.g., 'PROJ-123', 'ABC-456')",
        min_length=1,
        max_length=50
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable"
    )
    
    @field_validator('issue_key')
    @classmethod
    def validate_issue_key(cls, v: str) -> str:
        """Validate issue key format."""
        v = v.strip().upper()
        if not v or '-' not in v:
            raise ValueError("Issue key must be in format 'PROJECT-NUMBER' (e.g., 'PROJ-123')")
        return v


class SearchIssuesInput(BaseModel):
    """Input model for searching issues with JQL."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    jql: str = Field(
        ...,
        description="JQL (Jira Query Language) query (e.g., 'project = MYPROJ AND status = \"In Progress\"')",
        min_length=1,
        max_length=1000
    )
    limit: Optional[int] = Field(
        default=20,
        description="Maximum number of issues to return",
        ge=1,
        le=100
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable"
    )


class GetProjectInfoInput(BaseModel):
    """Input model for fetching project details."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    project_key: str = Field(
        ...,
        description="Project key (e.g., 'PROJ', 'MYPROJECT')",
        min_length=1,
        max_length=50
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable"
    )
    
    @field_validator('project_key')
    @classmethod
    def validate_project_key(cls, v: str) -> str:
        """Validate and normalize project key."""
        return v.strip().upper()


class GetIssueCommentsInput(BaseModel):
    """Input model for fetching issue comments."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    issue_key: str = Field(
        ...,
        description="Issue key (e.g., 'PROJ-123')",
        min_length=1,
        max_length=50
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable"
    )
    
    @field_validator('issue_key')
    @classmethod
    def validate_issue_key(cls, v: str) -> str:
        """Validate issue key format."""
        v = v.strip().upper()
        if not v or '-' not in v:
            raise ValueError("Issue key must be in format 'PROJECT-NUMBER'")
        return v


class CreateIssueInput(BaseModel):
    """Input model for creating a new issue."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    project_key: str = Field(
        ...,
        description="Project key where the issue will be created (e.g., 'PROJ')",
        min_length=1,
        max_length=50
    )
    summary: str = Field(
        ...,
        description="Issue summary/title (e.g., 'Fix login bug')",
        min_length=1,
        max_length=255
    )
    description: Optional[str] = Field(
        default="",
        description="Detailed description of the issue",
        max_length=5000
    )
    issue_type: str = Field(
        default="Task",
        description="Issue type (e.g., 'Bug', 'Task', 'Story', 'Epic')",
        max_length=50
    )
    
    @field_validator('project_key')
    @classmethod
    def validate_project_key(cls, v: str) -> str:
        """Validate and normalize project key."""
        return v.strip().upper()


class AddCommentInput(BaseModel):
    """Input model for adding a comment to an issue."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    issue_key: str = Field(
        ...,
        description="Issue key (e.g., 'PROJ-123')",
        min_length=1,
        max_length=50
    )
    comment_text: str = Field(
        ...,
        description="Comment text to add",
        min_length=1,
        max_length=5000
    )
    
    @field_validator('issue_key')
    @classmethod
    def validate_issue_key(cls, v: str) -> str:
        """Validate issue key format."""
        v = v.strip().upper()
        if not v or '-' not in v:
            raise ValueError("Issue key must be in format 'PROJECT-NUMBER'")
        return v


class UpdateIssueStatusInput(BaseModel):
    """Input model for updating issue status/transition."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    issue_key: str = Field(
        ...,
        description="Issue key (e.g., 'PROJ-123')",
        min_length=1,
        max_length=50
    )
    status: str = Field(
        ...,
        description="Target status (e.g., 'In Progress', 'Done', 'To Do')",
        min_length=1,
        max_length=100
    )
    
    @field_validator('issue_key')
    @classmethod
    def validate_issue_key(cls, v: str) -> str:
        """Validate issue key format."""
        v = v.strip().upper()
        if not v or '-' not in v:
            raise ValueError("Issue key must be in format 'PROJECT-NUMBER'")
        return v


class AssignIssueInput(BaseModel):
    """Input model for assigning an issue to a user."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    
    issue_key: str = Field(
        ...,
        description="Issue key (e.g., 'PROJ-123')",
        min_length=1,
        max_length=50
    )
    assignee: str = Field(
        ...,
        description="Username or account ID of the assignee. Use 'unassigned' or empty string to unassign.",
        max_length=200
    )
    
    @field_validator('issue_key')
    @classmethod
    def validate_issue_key(cls, v: str) -> str:
        """Validate issue key format."""
        v = v.strip().upper()
        if not v or '-' not in v:
            raise ValueError("Issue key must be in format 'PROJECT-NUMBER'")
        return v


# ============================================================================
# Helper Functions
# ============================================================================

def _get_http_client() -> httpx.AsyncClient:
    """Create and return an HTTP client for Jira API requests."""
    if not JIRA_URL or not JIRA_EMAIL or not JIRA_API_TOKEN:
        raise ValueError(
            "Missing Jira configuration. Please set JIRA_URL, JIRA_EMAIL, and JIRA_API_TOKEN environment variables."
        )
    
    return httpx.AsyncClient(
        base_url=JIRA_URL,
        auth=(JIRA_EMAIL, JIRA_API_TOKEN),
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json"
        },
        timeout=DEFAULT_TIMEOUT
    )


def _handle_api_error(e: Exception) -> str:
    """Provide consistent, actionable error messages."""
    if isinstance(e, httpx.HTTPStatusError):
        status_code = e.response.status_code
        
        # Try to extract error message from response
        try:
            error_data = e.response.json()
            error_messages = error_data.get("errorMessages", [])
            if error_messages:
                detail = " - " + "; ".join(error_messages)
            else:
                detail = ""
        except:
            detail = ""
        
        if status_code == 400:
            return f"Error: Bad request{detail}. Please check your input parameters."
        elif status_code == 401:
            return "Error: Authentication failed. Please verify your JIRA_EMAIL and JIRA_API_TOKEN environment variables."
        elif status_code == 403:
            return f"Error: Permission denied{detail}. You don't have access to this resource."
        elif status_code == 404:
            return f"Error: Resource not found{detail}. Please verify the key/ID is correct."
        elif status_code == 429:
            return "Error: Rate limit exceeded. Please wait before making more requests."
        else:
            return f"Error: API request failed with status {status_code}{detail}"
    
    elif isinstance(e, httpx.TimeoutException):
        return "Error: Request timed out. Please try again or check your connection."
    
    elif isinstance(e, ValueError):
        return f"Error: {str(e)}"
    
    return f"Error: Unexpected error occurred - {type(e).__name__}: {str(e)}"


def _format_timestamp(timestamp_str: Optional[str]) -> str:
    """Format ISO timestamp to human-readable format."""
    if not timestamp_str:
        return "N/A"
    try:
        dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    except:
        return timestamp_str


def _format_issue_markdown(issue: Dict[str, Any]) -> str:
    """Format a single issue as markdown."""
    fields = issue.get("fields", {})
    
    # Basic info
    key = issue.get("key", "N/A")
    summary = fields.get("summary", "N/A")
    status = fields.get("status", {}).get("name", "N/A")
    issue_type = fields.get("issuetype", {}).get("name", "N/A")
    priority = fields.get("priority", {}).get("name", "N/A")
    
    # People
    assignee = fields.get("assignee")
    assignee_name = assignee.get("displayName", "Unassigned") if assignee else "Unassigned"
    reporter = fields.get("reporter")
    reporter_name = reporter.get("displayName", "Unknown") if reporter else "Unknown"
    
    # Dates
    created = _format_timestamp(fields.get("created"))
    updated = _format_timestamp(fields.get("updated"))
    
    # Description
    description = fields.get("description", "No description")
    if isinstance(description, dict):
        # Handle Atlassian Document Format (ADF)
        description = "See issue in Jira for formatted description"
    
    markdown = f"""## {key}: {summary}

**Status:** {status}  
**Type:** {issue_type}  
**Priority:** {priority}

**Assignee:** {assignee_name}  
**Reporter:** {reporter_name}

**Created:** {created}  
**Updated:** {updated}

**Description:**  
{description}
"""
    return markdown


def _format_issues_list_markdown(issues: List[Dict[str, Any]], total: int = 0) -> str:
    """Format a list of issues as markdown."""
    if not issues:
        return "No issues found."
    
    markdown = f"# Issues ({len(issues)}" + (f" of {total}" if total > len(issues) else "") + ")\n\n"
    
    for issue in issues:
        fields = issue.get("fields", {})
        key = issue.get("key", "N/A")
        summary = fields.get("summary", "N/A")
        status = fields.get("status", {}).get("name", "N/A")
        assignee = fields.get("assignee")
        assignee_name = assignee.get("displayName", "Unassigned") if assignee else "Unassigned"
        
        markdown += f"- **{key}**: {summary}\n"
        markdown += f"  - Status: {status}, Assignee: {assignee_name}\n\n"
    
    return markdown


def _format_project_markdown(project: Dict[str, Any]) -> str:
    """Format project information as markdown."""
    name = project.get("name", "N/A")
    key = project.get("key", "N/A")
    description = project.get("description", "No description")
    project_type = project.get("projectTypeKey", "N/A")
    lead = project.get("lead", {})
    lead_name = lead.get("displayName", "Unknown") if lead else "Unknown"
    
    markdown = f"""# Project: {name} ({key})

**Type:** {project_type}  
**Lead:** {lead_name}

**Description:**  
{description}
"""
    return markdown


def _format_comments_markdown(comments: List[Dict[str, Any]]) -> str:
    """Format issue comments as markdown."""
    if not comments:
        return "No comments found."
    
    markdown = f"# Comments ({len(comments)})\n\n"
    
    for i, comment in enumerate(comments, 1):
        author = comment.get("author", {})
        author_name = author.get("displayName", "Unknown")
        created = _format_timestamp(comment.get("created"))
        body = comment.get("body", "")
        
        # Handle ADF format
        if isinstance(body, dict):
            body = "See comment in Jira for formatted content"
        
        markdown += f"## Comment {i}\n"
        markdown += f"**Author:** {author_name}  \n"
        markdown += f"**Date:** {created}\n\n"
        markdown += f"{body}\n\n"
        markdown += "---\n\n"
    
    return markdown


# ============================================================================
# Read Operation Tools
# ============================================================================

@mcp.tool(
    name="jira_get_my_issues",
    annotations={
        "title": "Get My Assigned Jira Issues",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def jira_get_my_issues(params: GetMyIssuesInput) -> str:
    """Fetch issues assigned to the current user.
    
    Retrieves all issues assigned to the authenticated user, optionally filtered
    by status. This is useful for checking your current workload and priorities.
    
    Args:
        params (GetMyIssuesInput): Input parameters containing:
            - status (Optional[str]): Filter by status (e.g., 'In Progress', 'To Do')
            - limit (Optional[int]): Maximum number of issues to return (default: 20)
            - response_format (ResponseFormat): Output format ('markdown' or 'json')
    
    Returns:
        str: Formatted list of issues in requested format
    """
    try:
        # Build JQL query
        jql = "assignee = currentUser()"
        if params.status:
            jql += f' AND status = "{params.status}"'
        jql += " ORDER BY updated DESC"
        
        async with _get_http_client() as client:
            response = await client.get(
                "/rest/api/3/search/jql",
                params={
                    "jql": jql,
                    "maxResults": params.limit,
                    "fields": "summary,status,assignee,reporter,created,updated,priority,issuetype"
                }
            )
            response.raise_for_status()
            data = response.json()
        
        issues = data.get("issues", [])
        total = data.get("total", 0)
        
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "total": total,
                "count": len(issues),
                "issues": issues
            }, indent=2)
        else:
            return _format_issues_list_markdown(issues, total)
    
    except Exception as e:
        return _handle_api_error(e)


@mcp.tool(
    name="jira_get_issue",
    annotations={
        "title": "Get Specific Jira Issue Details",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def jira_get_issue(params: GetIssueInput) -> str:
    """Fetch detailed information about a specific issue.
    
    Retrieves comprehensive details about a Jira issue including summary, description,
    status, assignee, comments count, and more.
    
    Args:
        params (GetIssueInput): Input parameters containing:
            - issue_key (str): Issue key (e.g., 'PROJ-123')
            - response_format (ResponseFormat): Output format ('markdown' or 'json')
    
    Returns:
        str: Detailed issue information in requested format
    """
    try:
        async with _get_http_client() as client:
            response = await client.get(f"/rest/api/3/issue/{params.issue_key}")
            response.raise_for_status()
            issue = response.json()
        
        if params.response_format == ResponseFormat.JSON:
            return json.dumps(issue, indent=2)
        else:
            return _format_issue_markdown(issue)
    
    except Exception as e:
        return _handle_api_error(e)


@mcp.tool(
    name="jira_search_issues",
    annotations={
        "title": "Search Jira Issues with JQL",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def jira_search_issues(params: SearchIssuesInput) -> str:
    """Search for issues using JQL (Jira Query Language).
    
    Performs a flexible search using JQL to find issues matching specific criteria.
    JQL allows complex queries combining multiple conditions.
    
    Example JQL queries:
    - 'project = MYPROJ AND status = "In Progress"'
    - 'assignee = currentUser() AND priority = High'
    - 'created >= -7d AND type = Bug'
    
    Args:
        params (SearchIssuesInput): Input parameters containing:
            - jql (str): JQL query string
            - limit (Optional[int]): Maximum number of results (default: 20)
            - response_format (ResponseFormat): Output format ('markdown' or 'json')
    
    Returns:
        str: List of matching issues in requested format
    """
    try:
        async with _get_http_client() as client:
            response = await client.get(
                "/rest/api/3/search/jql",
                params={
                    "jql": params.jql,
                    "maxResults": params.limit,
                    "fields": "summary,status,assignee,reporter,created,updated,priority,issuetype"
                }
            )
            response.raise_for_status()
            data = response.json()
        
        issues = data.get("issues", [])
        total = data.get("total", 0)
        
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "total": total,
                "count": len(issues),
                "issues": issues
            }, indent=2)
        else:
            return _format_issues_list_markdown(issues, total)
    
    except Exception as e:
        return _handle_api_error(e)


@mcp.tool(
    name="jira_get_project_info",
    annotations={
        "title": "Get Jira Project Information",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def jira_get_project_info(params: GetProjectInfoInput) -> str:
    """Fetch detailed information about a Jira project.
    
    Retrieves project details including name, description, lead, issue types,
    and other project configuration.
    
    Args:
        params (GetProjectInfoInput): Input parameters containing:
            - project_key (str): Project key (e.g., 'PROJ', 'MYPROJECT')
            - response_format (ResponseFormat): Output format ('markdown' or 'json')
    
    Returns:
        str: Project information in requested format
    """
    try:
        async with _get_http_client() as client:
            response = await client.get(f"/rest/api/3/project/{params.project_key}")
            response.raise_for_status()
            project = response.json()
        
        if params.response_format == ResponseFormat.JSON:
            return json.dumps(project, indent=2)
        else:
            return _format_project_markdown(project)
    
    except Exception as e:
        return _handle_api_error(e)


@mcp.tool(
    name="jira_get_issue_comments",
    annotations={
        "title": "Get Comments on Jira Issue",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def jira_get_issue_comments(params: GetIssueCommentsInput) -> str:
    """Fetch all comments on a specific issue.
    
    Retrieves the comment thread for an issue, including author, timestamp,
    and comment content.
    
    Args:
        params (GetIssueCommentsInput): Input parameters containing:
            - issue_key (str): Issue key (e.g., 'PROJ-123')
            - response_format (ResponseFormat): Output format ('markdown' or 'json')
    
    Returns:
        str: List of comments in requested format
    """
    try:
        async with _get_http_client() as client:
            response = await client.get(f"/rest/api/3/issue/{params.issue_key}/comment")
            response.raise_for_status()
            data = response.json()
        
        comments = data.get("comments", [])
        
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "total": len(comments),
                "comments": comments
            }, indent=2)
        else:
            return _format_comments_markdown(comments)
    
    except Exception as e:
        return _handle_api_error(e)


# ============================================================================
# Write Operation Tools
# ============================================================================

@mcp.tool(
    name="jira_create_issue",
    annotations={
        "title": "Create New Jira Issue",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def jira_create_issue(params: CreateIssueInput) -> str:
    """Create a new issue in a Jira project.
    
    Creates a new issue with the specified summary, description, and type.
    Returns the created issue key and URL.
    
    Args:
        params (CreateIssueInput): Input parameters containing:
            - project_key (str): Project key where issue will be created
            - summary (str): Issue title/summary
            - description (Optional[str]): Detailed description
            - issue_type (str): Issue type (default: 'Task')
    
    Returns:
        str: Success message with created issue key and URL, or error message
    """
    try:
        # Prepare issue data
        issue_data = {
            "fields": {
                "project": {"key": params.project_key},
                "summary": params.summary,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": params.description or "No description provided"
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {"name": params.issue_type}
            }
        }
        
        async with _get_http_client() as client:
            response = await client.post(
                "/rest/api/3/issue",
                json=issue_data
            )
            response.raise_for_status()
            result = response.json()
        
        issue_key = result.get("key")
        issue_url = f"{JIRA_URL}/browse/{issue_key}"
        
        return f"""✅ Successfully created issue!

**Issue Key:** {issue_key}
**URL:** {issue_url}
**Type:** {params.issue_type}
**Summary:** {params.summary}
"""
    
    except Exception as e:
        return _handle_api_error(e)


@mcp.tool(
    name="jira_add_comment",
    annotations={
        "title": "Add Comment to Jira Issue",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def jira_add_comment(params: AddCommentInput) -> str:
    """Add a comment to an existing Jira issue.
    
    Posts a new comment to the specified issue. Comments are visible to all
    users with access to the issue.
    
    Args:
        params (AddCommentInput): Input parameters containing:
            - issue_key (str): Issue key (e.g., 'PROJ-123')
            - comment_text (str): Comment content to add
    
    Returns:
        str: Success message with comment details, or error message
    """
    try:
        # Prepare comment data (using Atlassian Document Format)
        comment_data = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": params.comment_text
                            }
                        ]
                    }
                ]
            }
        }
        
        async with _get_http_client() as client:
            response = await client.post(
                f"/rest/api/3/issue/{params.issue_key}/comment",
                json=comment_data
            )
            response.raise_for_status()
            result = response.json()
        
        comment_id = result.get("id")
        author = result.get("author", {}).get("displayName", "Unknown")
        
        return f"""✅ Successfully added comment!

**Issue:** {params.issue_key}
**Comment ID:** {comment_id}
**Author:** {author}
"""
    
    except Exception as e:
        return _handle_api_error(e)


@mcp.tool(
    name="jira_update_issue_status",
    annotations={
        "title": "Update Jira Issue Status",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def jira_update_issue_status(params: UpdateIssueStatusInput) -> str:
    """Transition an issue to a new status.
    
    Updates the issue status by performing a workflow transition. The available
    transitions depend on the current status and workflow configuration.
    
    Common transitions: 'To Do', 'In Progress', 'Done', 'Blocked', 'In Review'
    
    Args:
        params (UpdateIssueStatusInput): Input parameters containing:
            - issue_key (str): Issue key (e.g., 'PROJ-123')
            - status (str): Target status name
    
    Returns:
        str: Success message or error with available transitions
    """
    try:
        async with _get_http_client() as client:
            # First, get available transitions
            transitions_response = await client.get(
                f"/rest/api/3/issue/{params.issue_key}/transitions"
            )
            transitions_response.raise_for_status()
            transitions_data = transitions_response.json()
            
            transitions = transitions_data.get("transitions", [])
            
            # Find matching transition
            target_transition = None
            for transition in transitions:
                if transition.get("to", {}).get("name", "").lower() == params.status.lower():
                    target_transition = transition
                    break
            
            if not target_transition:
                available = [t.get("to", {}).get("name", "Unknown") for t in transitions]
                return f"""❌ Cannot transition to '{params.status}'.

**Available transitions from current status:**
{', '.join(available)}

Please use one of the available transition names."""
            
            # Perform the transition
            transition_id = target_transition.get("id")
            transition_data = {
                "transition": {"id": transition_id}
            }
            
            response = await client.post(
                f"/rest/api/3/issue/{params.issue_key}/transitions",
                json=transition_data
            )
            response.raise_for_status()
        
        new_status = target_transition.get("to", {}).get("name", params.status)
        return f"""✅ Successfully updated issue status!

**Issue:** {params.issue_key}
**New Status:** {new_status}
"""
    
    except Exception as e:
        return _handle_api_error(e)


@mcp.tool(
    name="jira_assign_issue",
    annotations={
        "title": "Assign Jira Issue to User",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def jira_assign_issue(params: AssignIssueInput) -> str:
    """Assign an issue to a user or unassign it.
    
    Changes the assignee of an issue. Use 'unassigned', empty string, or null
    to remove the current assignee.
    
    Args:
        params (AssignIssueInput): Input parameters containing:
            - issue_key (str): Issue key (e.g., 'PROJ-123')
            - assignee (str): Username, account ID, or 'unassigned' to remove assignee
    
    Returns:
        str: Success message with assignment details, or error message
    """
    try:
        # Handle unassignment
        if params.assignee.lower() in ["unassigned", "", "null", "none"]:
            assignee_data = {"accountId": None}
            assignee_name = "Unassigned"
        else:
            assignee_data = {"account": params.assignee}
            assignee_name = params.assignee
        
        async with _get_http_client() as client:
            response = await client.put(
                f"/rest/api/3/issue/{params.issue_key}/assignee/jql",
                json=assignee_data
            )
            response.raise_for_status()
        
        return f"""✅ Successfully updated assignee!

**Issue:** {params.issue_key}
**Assignee:** {assignee_name}
"""
    
    except Exception as e:
        return _handle_api_error(e)


# ============================================================================
# Server Entrypoint
# ============================================================================

if __name__ == "__main__":
    # Validate configuration on startup
    if not JIRA_URL or not JIRA_EMAIL or not JIRA_API_TOKEN:
        print("⚠️  Warning: Jira configuration incomplete!")
        print("Please set the following environment variables:")
        print("  - JIRA_URL (e.g., https://your-domain.atlassian.net)")
        print("  - JIRA_EMAIL (your Jira account email)")
        print("  - JIRA_API_TOKEN (your Jira API token)")
        print()
    
    # Run the server with stdio transport (for local Claude Desktop integration)
    mcp.run()