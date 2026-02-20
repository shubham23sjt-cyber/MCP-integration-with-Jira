#!/usr/bin/env python3
"""
Demonstration script for Jira MCP Server

This script demonstrates the capabilities of the Jira MCP Server by simulating
various interactions. It shows the tools available and example usage patterns.
"""

import json

def print_header(title):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def print_tool(name, description, example):
    """Print tool information."""
    print(f"🔧 {name}")
    print(f"   {description}")
    print(f"   Example: \"{example}\"")
    print()


def main():
    """Display demonstration of Jira MCP Server capabilities."""
    
    print_header("JIRA MCP SERVER - DEMONSTRATION")
    
    print("This server enables natural language interaction with Jira through Claude AI.")
    print("Below are the available tools and example queries you can use.")
    
    # Read Operations
    print_header("READ OPERATIONS")
    
    print_tool(
        "jira_get_my_issues",
        "Fetch issues assigned to you with optional status filtering",
        "Show me my open tickets"
    )
    
    print_tool(
        "jira_get_issue",
        "Get detailed information about a specific issue",
        "What's the status of PROJ-123?"
    )
    
    print_tool(
        "jira_search_issues",
        "Search issues using JQL (Jira Query Language)",
        "Find all bugs in project DEMO that are high priority"
    )
    
    print_tool(
        "jira_get_project_info",
        "Get detailed information about a project",
        "Tell me about project DEMO"
    )
    
    print_tool(
        "jira_get_issue_comments",
        "Fetch all comments on an issue",
        "Show me the comments on PROJ-456"
    )
    
    # Write Operations
    print_header("WRITE OPERATIONS")
    
    print_tool(
        "jira_create_issue",
        "Create a new issue in a project",
        "Create a bug in project DEMO about login errors"
    )
    
    print_tool(
        "jira_add_comment",
        "Add a comment to an existing issue",
        "Add a comment to PROJ-123 saying the fix is deployed"
    )
    
    print_tool(
        "jira_update_issue_status",
        "Transition an issue to a new status",
        "Move PROJ-456 to In Progress"
    )
    
    print_tool(
        "jira_assign_issue",
        "Assign an issue to a user or unassign it",
        "Assign PROJ-789 to john.doe"
    )
    
    # Natural Language Examples
    print_header("NATURAL LANGUAGE QUERY EXAMPLES")
    
    examples = [
        "Show me all my tickets that are in progress",
        "What's blocking PROJ-123?",
        "Create a new task in DEMO project to update the documentation",
        "Find all high priority bugs created this week",
        "Add a comment to ABC-456 with the latest update",
        "Change the status of PROJ-789 to Done",
        "Who is working on DEMO-234?",
        "List all open issues in the SALES project",
        "Create a story in MARKETING about the new campaign",
        "What projects do we have?",
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"{i:2d}. \"{example}\"")
    
    # JQL Examples
    print_header("JQL SEARCH EXAMPLES")
    
    jql_examples = [
        ("My open issues", "assignee = currentUser() AND status != Done"),
        ("High priority bugs", "priority = High AND type = Bug"),
        ("Recent issues", "created >= -7d ORDER BY created DESC"),
        ("Project issues", "project = DEMO AND status = 'In Progress'"),
        ("Unassigned tasks", "assignee is EMPTY AND type = Task"),
        ("Issues with text", "text ~ 'login' AND created >= startOfWeek()"),
    ]
    
    for desc, jql in jql_examples:
        print(f"📋 {desc}")
        print(f"   JQL: {jql}")
        print()
    
    # Configuration Example
    print_header("CONFIGURATION EXAMPLE")
    
    config = {
        "mcpServers": {
            "jira": {
                "command": "python",
                "args": ["/absolute/path/to/jira_mcp.py"],
                "env": {
                    "JIRA_URL": "https://your-company.atlassian.net",
                    "JIRA_EMAIL": "your-email@example.com",
                    "JIRA_API_TOKEN": "your-api-token-here"
                }
            }
        }
    }
    
    print("Claude Desktop Configuration (claude_desktop_config.json):")
    print()
    print(json.dumps(config, indent=2))
    
    # Features Summary
    print_header("KEY FEATURES")
    
    features = [
        "✅ Natural language queries - Just ask in plain English",
        "✅ Full CRUD operations - Create, Read, Update issues",
        "✅ JQL support - Powerful search capabilities",
        "✅ Multiple output formats - Markdown (human-readable) or JSON (machine-readable)",
        "✅ Comment management - View and add comments",
        "✅ Status transitions - Move issues through workflow",
        "✅ Assignment control - Assign/unassign issues",
        "✅ Project information - Get project details",
        "✅ Error handling - Clear, actionable error messages",
        "✅ Secure - Uses API tokens, no password storage",
    ]
    
    for feature in features:
        print(f"  {feature}")
    
    print()
    
    # Next Steps
    print_header("GETTING STARTED")
    
    steps = [
        "1. Install dependencies: pip install -r requirements.txt",
        "2. Get your Jira API token from: https://id.atlassian.com/manage-profile/security/api-tokens",
        "3. Configure Claude Desktop with your Jira credentials",
        "4. Restart Claude Desktop",
        "5. Start asking questions about your Jira issues!",
    ]
    
    for step in steps:
        print(f"  {step}")
    
    print()
    print("For detailed setup instructions, see README.md")
    print()
    
    # Footer
    print_header("RESOURCES")
    
    resources = [
        ("MCP Documentation", "https://modelcontextprotocol.io/"),
        ("Jira REST API", "https://developer.atlassian.com/cloud/jira/platform/rest/v3/"),
        ("JQL Guide", "https://support.atlassian.com/jira-software-cloud/docs/what-is-advanced-search-in-jira-cloud/"),
        ("Claude Desktop", "https://claude.ai/download"),
    ]
    
    for name, url in resources:
        print(f"  📚 {name}: {url}")
    
    print()
    print("=" * 80)
    print()


if __name__ == "__main__":
    main()