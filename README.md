# Jira MCP Server

A Model Context Protocol (MCP) server that integrates with Jira API, enabling natural language interaction with Jira through Claude AI.

## Overview

This MCP server allows you to interact with Jira using natural language queries like:
- "Show me my open Jira tickets"
- "What's the status of ticket ABC-123?"
- "Create a new bug in project XYZ about login issues"
- "Add a comment to PROJ-456 saying the fix is ready for review"

## Features

### Read Operations
- **jira_get_my_issues** - Fetch your assigned issues with optional status filtering
- **jira_get_issue** - Get detailed information about a specific issue
- **jira_search_issues** - Search issues using JQL (Jira Query Language)
- **jira_get_project_info** - Get project details and configuration
- **jira_get_issue_comments** - Fetch all comments on an issue

### Write Operations
- **jira_create_issue** - Create new issues with summary, description, and type
- **jira_add_comment** - Add comments to existing issues
- **jira_update_issue_status** - Transition issues between statuses
- **jira_assign_issue** - Assign or unassign issues to users

## Prerequisites

1. **Python 3.10 or higher**
2. **Jira Cloud account** with API access
3. **Jira API Token** - [Create one here](https://id.atlassian.com/manage-profile/security/api-tokens)
4. **Claude Desktop** - [Download here](https://claude.ai/download)

## Installation

### Step 1: Clone or Download

Save the following files to a directory (e.g., `~/jira-mcp-server/`):
- `jira_mcp.py` - Main server implementation
- `requirements.txt` - Python dependencies

### Step 2: Install Dependencies

```bash
cd ~/jira-mcp-server
pip install -r requirements.txt
```

Or install globally:
```bash
pip install mcp httpx pydantic
```

### Step 3: Get Your Jira Credentials

1. **Jira URL**: Your Jira instance URL (e.g., `https://your-company.atlassian.net`)
2. **Email**: Your Jira account email
3. **API Token**: Create at https://id.atlassian.com/manage-profile/security/api-tokens

### Step 4: Configure Claude Desktop

Edit your Claude Desktop configuration file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

Add this configuration:

```json
{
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
```

**Important**: Replace the following:
- `/absolute/path/to/jira_mcp.py` - Full path to the jira_mcp.py file
- `https://your-company.atlassian.net` - Your Jira URL
- `your-email@example.com` - Your Jira account email
- `your-api-token-here` - Your Jira API token

### Step 5: Restart Claude Desktop

Completely quit and restart Claude Desktop for the changes to take effect.

## Verification

To verify the server is working:

1. Open Claude Desktop
2. Look for the 🔌 icon in the bottom-right corner
3. Click it to see available MCP servers
4. You should see "jira" listed with all the tools

## Usage Examples

Once configured, you can interact with Jira using natural language:

### Viewing Your Issues
```
Show me my open Jira tickets
```

```
What issues are assigned to me that are in progress?
```

### Getting Issue Details
```
What's the status of PROJ-123?
```

```
Show me all the details about ticket ABC-456
```

### Searching Issues
```
Find all bugs in project MYPROJECT that are high priority
```

```
Search for issues created in the last 7 days assigned to me
```

### Creating Issues
```
Create a new bug in project DEMO about "Login button not working" with description "Users report that clicking the login button does nothing"
```

### Adding Comments
```
Add a comment to PROJ-123 saying "Fixed in latest deployment"
```

### Updating Status
```
Move PROJ-456 to In Progress
```

```
Mark ABC-789 as Done
```

### Assigning Issues
```
Assign PROJ-123 to john.doe
```

```
Unassign ticket ABC-456
```

## JQL Examples

The `jira_search_issues` tool accepts JQL (Jira Query Language) for powerful searching:

```
project = MYPROJECT AND status = "In Progress"
```

```
assignee = currentUser() AND priority = High
```

```
created >= -7d AND type = Bug
```

```
project = DEMO AND status != Done ORDER BY priority DESC
```

```
text ~ "login" AND created >= startOfWeek()
```

## Tool Details

### Read Operations

#### jira_get_my_issues
Fetches issues assigned to you with optional filtering.

**Parameters:**
- `status` (optional): Filter by status (e.g., "In Progress", "To Do")
- `limit` (optional): Max results (1-100, default: 20)
- `response_format` (optional): "markdown" or "json"

**Example:**
```
Get my issues that are in progress
```

#### jira_get_issue
Gets detailed information about a specific issue.

**Parameters:**
- `issue_key` (required): Issue key like "PROJ-123"
- `response_format` (optional): "markdown" or "json"

**Example:**
```
Show me the details of PROJ-123
```

#### jira_search_issues
Search issues using JQL queries.

**Parameters:**
- `jql` (required): JQL query string
- `limit` (optional): Max results (1-100, default: 20)
- `response_format` (optional): "markdown" or "json"

**Example:**
```
Search for: project = DEMO AND status = "In Progress"
```

#### jira_get_project_info
Gets information about a project.

**Parameters:**
- `project_key` (required): Project key like "PROJ"
- `response_format` (optional): "markdown" or "json"

**Example:**
```
Tell me about project DEMO
```

#### jira_get_issue_comments
Fetches all comments on an issue.

**Parameters:**
- `issue_key` (required): Issue key like "PROJ-123"
- `response_format` (optional): "markdown" or "json"

**Example:**
```
Show me the comments on PROJ-123
```

### Write Operations

#### jira_create_issue
Creates a new issue in a project.

**Parameters:**
- `project_key` (required): Project key like "PROJ"
- `summary` (required): Issue title
- `description` (optional): Detailed description
- `issue_type` (optional): "Bug", "Task", "Story", etc. (default: "Task")

**Example:**
```
Create a bug in project DEMO titled "Login error" with description "Users cannot login"
```

#### jira_add_comment
Adds a comment to an issue.

**Parameters:**
- `issue_key` (required): Issue key like "PROJ-123"
- `comment_text` (required): Comment content

**Example:**
```
Add a comment to PROJ-123: "This has been fixed and deployed"
```

#### jira_update_issue_status
Transitions an issue to a new status.

**Parameters:**
- `issue_key` (required): Issue key like "PROJ-123"
- `status` (required): Target status (e.g., "In Progress", "Done")

**Example:**
```
Change PROJ-123 status to Done
```

#### jira_assign_issue
Assigns an issue to a user or unassigns it.

**Parameters:**
- `issue_key` (required): Issue key like "PROJ-123"
- `assignee` (required): Username or "unassigned" to remove

**Example:**
```
Assign PROJ-123 to jane.smith
```

## Response Formats

All read operations support two output formats:

### Markdown (Default)
Human-readable formatted output with headers, lists, and clear structure.

### JSON
Machine-readable structured data suitable for programmatic processing.

To specify format in natural language:
```
Show me PROJ-123 in JSON format
```

## Troubleshooting

### Server Not Appearing in Claude
1. Check that the path to `jira_mcp.py` is absolute (not relative)
2. Ensure Python is in your PATH
3. Verify the JSON configuration is valid (no trailing commas)
4. Restart Claude Desktop completely

### Authentication Errors
1. Verify your JIRA_URL doesn't have a trailing slash
2. Check your API token is correct
3. Ensure your email matches your Jira account
4. Test the credentials with a simple curl command:
```bash
curl -u your-email@example.com:your-api-token \
  https://your-company.atlassian.net/rest/api/3/myself
```

### Permission Errors
- Ensure your Jira account has the necessary permissions
- Some operations require specific project roles
- Check with your Jira administrator if needed

### Issues Not Found
- Verify the issue key format (e.g., "PROJ-123" not "proj-123")
- Ensure you have access to view the issue
- Check that the project key is correct

## Security Notes

- **Never commit** your API token to version control
- Store credentials in environment variables or configuration files outside your codebase
- The API token has the same permissions as your Jira account
- Regularly rotate your API tokens for security

## Advanced Configuration

### Using Different Python Version

If you need to use a specific Python version:

```json
{
  "mcpServers": {
    "jira": {
      "command": "/usr/local/bin/python3.11",
      "args": ["/path/to/jira_mcp.py"],
      "env": { ... }
    }
  }
}
```

### Running with Virtual Environment

```json
{
  "mcpServers": {
    "jira": {
      "command": "/path/to/venv/bin/python",
      "args": ["/path/to/jira_mcp.py"],
      "env": { ... }
    }
  }
}
```

### Multiple Jira Instances

You can configure multiple Jira servers:

```json
{
  "mcpServers": {
    "jira-work": {
      "command": "python",
      "args": ["/path/to/jira_mcp.py"],
      "env": {
        "JIRA_URL": "https://work-company.atlassian.net",
        "JIRA_EMAIL": "work@example.com",
        "JIRA_API_TOKEN": "work-token"
      }
    },
    "jira-personal": {
      "command": "python",
      "args": ["/path/to/jira_mcp.py"],
      "env": {
        "JIRA_URL": "https://personal.atlassian.net",
        "JIRA_EMAIL": "personal@example.com",
        "JIRA_API_TOKEN": "personal-token"
      }
    }
  }
}
```

## Technical Details

### Architecture
- Built with FastMCP framework
- Uses httpx for async HTTP requests
- Pydantic for input validation
- Supports both Markdown and JSON responses

### API Compatibility
- Jira Cloud REST API v3
- Requires Jira Cloud (not Jira Server/Data Center)

### Transport
- Uses stdio transport for local Claude Desktop integration
- Runs as a subprocess of Claude Desktop

## Development

### Running Standalone
```bash
python jira_mcp.py
```

### Testing with MCP Inspector
```bash
npx @modelcontextprotocol/inspector python jira_mcp.py
```

## License

This MCP server is provided as-is for integration with Jira and Claude AI.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify your Jira API credentials
3. Test with the MCP Inspector
4. Review Claude Desktop logs

## Contributing

Contributions are welcome! Areas for improvement:
- Additional Jira operations (sprints, boards, etc.)
- Enhanced error handling
- Support for attachments
- Bulk operations
- Custom field support

## Acknowledgments

- Built with the [Model Context Protocol](https://modelcontextprotocol.io/)
- Uses [FastMCP](https://github.com/modelcontextprotocol/python-sdk) framework
- Integrates with [Jira Cloud REST API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
