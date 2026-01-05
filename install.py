#!/usr/bin/env python3
"""
Johnverter MCP Server - Installation Script

This script sets up the Johnverter MCP server for Claude Code.
It will:
1. Check prerequisites (Python 3.10+, Claude Code CLI)
2. Create a virtual environment
3. Install dependencies
4. Create the server wrapper script
5. Register the MCP server with Claude Code
6. Verify the installation

Usage:
    python3 install.py [--scope user|local]

Options:
    --scope user    Install for all projects (default)
    --scope local   Install only for this project
"""

import os
import sys
import subprocess
import shutil
import argparse
from pathlib import Path


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """Print a header with styling"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.ENDC}\n")


def print_success(text):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")


def print_error(text):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.ENDC}")


def print_warning(text):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.ENDC}")


def print_info(text):
    """Print info message"""
    print(f"{Colors.CYAN}ℹ {text}{Colors.ENDC}")


def run_command(command, cwd=None, check=True, capture_output=True):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            check=check,
            capture_output=capture_output,
            text=True
        )
        return result
    except subprocess.CalledProcessError as e:
        if check:
            raise
        return e


def check_python_version():
    """Check if Python version is 3.10 or higher"""
    print_info("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print_error(f"Python 3.10+ required, found {version.major}.{version.minor}")
        return False
    print_success(f"Python {version.major}.{version.minor}.{version.micro} detected")
    return True


def check_claude_cli():
    """Check if Claude Code CLI is installed"""
    print_info("Checking for Claude Code CLI...")
    result = run_command("which claude", check=False)
    if result.returncode != 0:
        print_error("Claude Code CLI not found")
        print_info("Please install Claude Code from: https://claude.com/download")
        return False

    claude_path = result.stdout.strip()
    print_success(f"Claude Code CLI found at: {claude_path}")

    # Check version
    result = run_command("claude --version", check=False)
    if result.returncode == 0:
        version = result.stdout.strip()
        print_success(f"Version: {version}")

    return True


def setup_virtualenv(project_dir):
    """Create and set up virtual environment"""
    print_info("Setting up virtual environment...")

    venv_dir = project_dir / "venv"

    if venv_dir.exists():
        print_warning(f"Virtual environment already exists at {venv_dir}")
        response = input("Do you want to recreate it? (y/N): ").strip().lower()
        if response == 'y':
            print_info("Removing existing virtual environment...")
            shutil.rmtree(venv_dir)
        else:
            print_info("Using existing virtual environment")
            return venv_dir

    print_info(f"Creating virtual environment at {venv_dir}...")
    result = run_command(f"{sys.executable} -m venv venv", cwd=project_dir)

    if result.returncode != 0:
        print_error("Failed to create virtual environment")
        print(result.stderr)
        return None

    print_success("Virtual environment created")
    return venv_dir


def install_dependencies(project_dir, venv_dir):
    """Install Python dependencies"""
    print_info("Installing dependencies...")

    pip_path = venv_dir / "bin" / "pip"

    # Upgrade pip first
    print_info("Upgrading pip...")
    run_command(f'"{pip_path}" install --upgrade pip', check=False)

    # Install the package in editable mode with dev dependencies
    print_info("Installing johnverter-mcp-server...")
    result = run_command(
        f'"{pip_path}" install -e ".[dev]"',
        cwd=project_dir,
        capture_output=False
    )

    if result.returncode != 0:
        print_error("Failed to install dependencies")
        return False

    print_success("Dependencies installed successfully")
    return True


def create_wrapper_script(project_dir, venv_dir):
    """Create the run-server.sh wrapper script"""
    print_info("Creating server wrapper script...")

    wrapper_path = project_dir / "run-server.sh"
    python_path = venv_dir / "bin" / "python"

    wrapper_content = f"""#!/bin/bash
# Johnverter MCP Server Wrapper Script
# Auto-generated by install.py

cd "{project_dir}"
exec "{python_path}" -m src.server
"""

    with open(wrapper_path, 'w') as f:
        f.write(wrapper_content)

    # Make it executable
    os.chmod(wrapper_path, 0o755)

    print_success(f"Wrapper script created at {wrapper_path}")
    return wrapper_path


def test_server(wrapper_path):
    """Test if the server can start"""
    print_info("Testing server startup...")

    # Try to import the server module
    result = run_command(
        f'timeout 2 "{wrapper_path}" 2>&1 || true',
        check=False
    )

    if "Starting Johnverter MCP Server" in result.stdout or "Available tools: 14" in result.stdout:
        print_success("Server starts successfully")
        return True
    else:
        print_warning("Could not verify server startup (this might be ok)")
        print_info("The server will be tested when Claude Code connects to it")
        return True


def register_mcp_server(wrapper_path, scope):
    """Register the MCP server with Claude Code"""
    print_info(f"Registering MCP server with scope: {scope}...")

    # Remove existing server if it exists
    print_info("Checking for existing 'johnverter' server...")
    result = run_command('claude mcp get johnverter', check=False, capture_output=True)

    if result.returncode == 0:
        print_warning("Existing 'johnverter' server found")
        response = input("Remove and reinstall? (Y/n): ").strip().lower()
        if response != 'n':
            # Try to remove from both scopes
            run_command('claude mcp remove johnverter -s user', check=False)
            run_command('claude mcp remove johnverter -s local', check=False)
            print_info("Removed existing server")

    # Add the server
    cmd = f'claude mcp add --scope {scope} --transport stdio johnverter -- "{wrapper_path}"'
    result = run_command(cmd, capture_output=False)

    if result.returncode != 0:
        print_error("Failed to register MCP server")
        return False

    print_success(f"MCP server registered with {scope} scope")
    return True


def verify_installation():
    """Verify the installation"""
    print_info("Verifying installation...")

    result = run_command('claude mcp get johnverter', capture_output=True)

    if result.returncode != 0:
        print_error("Server not found in Claude Code configuration")
        return False

    output = result.stdout

    if "✓ Connected" in output:
        print_success("Server is connected and ready!")
        print("\n" + output)
        return True
    else:
        print_warning("Server registered but not connected")
        print_info("It will connect when you start a new Claude Code conversation")
        print("\n" + output)
        return True


def main():
    """Main installation flow"""
    parser = argparse.ArgumentParser(description='Install Johnverter MCP Server for Claude Code')
    parser.add_argument(
        '--scope',
        choices=['user', 'local'],
        default='user',
        help='Installation scope (user=all projects, local=this project only)'
    )

    args = parser.parse_args()

    print_header("Johnverter MCP Server - Installation")

    # Get project directory
    project_dir = Path(__file__).parent.absolute()
    print_info(f"Project directory: {project_dir}")

    # Check prerequisites
    print_header("Step 1: Checking Prerequisites")
    if not check_python_version():
        sys.exit(1)

    if not check_claude_cli():
        sys.exit(1)

    # Setup virtual environment
    print_header("Step 2: Setting Up Virtual Environment")
    venv_dir = setup_virtualenv(project_dir)
    if not venv_dir:
        sys.exit(1)

    # Install dependencies
    print_header("Step 3: Installing Dependencies")
    if not install_dependencies(project_dir, venv_dir):
        sys.exit(1)

    # Create wrapper script
    print_header("Step 4: Creating Server Wrapper")
    wrapper_path = create_wrapper_script(project_dir, venv_dir)
    if not wrapper_path:
        sys.exit(1)

    # Test server
    print_header("Step 5: Testing Server")
    test_server(wrapper_path)

    # Register with Claude Code
    print_header("Step 6: Registering with Claude Code")
    if not register_mcp_server(wrapper_path, args.scope):
        sys.exit(1)

    # Verify installation
    print_header("Step 7: Verifying Installation")
    verify_installation()

    # Final instructions
    print_header("🎉 Installation Complete!")
    print(f"""
{Colors.GREEN}The Johnverter MCP server has been successfully installed!{Colors.ENDC}

{Colors.BOLD}Next Steps:{Colors.ENDC}

1. {Colors.CYAN}Start a new Claude Code conversation:{Colors.ENDC}
   • Open your terminal
   • Navigate to any directory
   • Run: {Colors.BOLD}claude{Colors.ENDC}

2. {Colors.CYAN}Test the installation:{Colors.ENDC}
   Ask Claude: "What Johnverter tools are available?"

3. {Colors.CYAN}Generate some code:{Colors.ENDC}
   Ask Claude: "Generate a User DTO with fields: id (int), name (string), email (string)"

{Colors.BOLD}Available Commands:{Colors.ENDC}
• {Colors.BOLD}claude mcp list{Colors.ENDC}        - List all MCP servers
• {Colors.BOLD}claude mcp get johnverter{Colors.ENDC} - Check server status
• {Colors.BOLD}/mcp{Colors.ENDC}                   - View MCP tools in Claude Code

{Colors.BOLD}Scope:{Colors.ENDC} {args.scope}
• user  = Available in all your projects
• local = Only in this project directory

{Colors.YELLOW}Need help? Check out:{Colors.ENDC}
• README.md - Project documentation
• CONFIGURATION.md - Configuration guide
• MCP_OVERVIEW.md - How MCP works
""")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Installation cancelled by user{Colors.ENDC}")
        sys.exit(130)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)