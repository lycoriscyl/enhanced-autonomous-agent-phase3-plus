#!/usr/bin/env python3
"""
Enhanced Autonomous Agent for Kali Linux with Ollama Integration
Plugin-based architecture with comprehensive security tool support
Phase 1 Implementation - Targeting 10% Kali Tool Coverage
"""

import os
import sys
import json
import subprocess
import logging
import time
import threading
import importlib
import inspect
import hashlib
import uuid
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Union, Tuple
from datetime import datetime
from pathlib import Path
import argparse
import configparser
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
import csv
import sqlite3
from contextlib import contextmanager

# Third-party imports with fallback installation
try:
    import ollama
    import requests
    import xmltodict
    import pandas as pd
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    import schedule
except ImportError as e:
    print(f"Installing required modules...")
    subprocess.run([sys.executable, "-m", "pip", "install", 
                   "ollama", "requests", "xmltodict", "pandas", 
                   "reportlab", "schedule"], check=True)
    import ollama
    import requests
    import xmltodict
    import pandas as pd
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    import schedule


@dataclass
class ScanResult:
    """Data class for scan results"""
    timestamp: str
    tool_name: str
    target: str
    command: str
    success: bool
    raw_output: str
    parsed_data: Dict[str, Any]
    mitre_tactics: List[str] = None
    risk_score: float = 0.0


@dataclass
class PluginInfo:
    """Plugin metadata information"""
    name: str
    version: str
    description: str
    author: str
    category: str
    requires_root: bool
    dependencies: List[str]


class PluginInterface(ABC):
    """Abstract base class for all plugins"""

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger(f"plugin.{self.get_info().name}")

    @abstractmethod
    def get_info(self) -> PluginInfo:
        """Return plugin information"""
        pass

    @abstractmethod
    def execute(self, action: str, **kwargs) -> ScanResult:
        """Execute plugin action"""
        pass

    def validate_requirements(self) -> Tuple[bool, List[str]]:
        """Validate plugin requirements"""
        errors = []
        info = self.get_info()

        # Check root access if required
        if info.requires_root and os.getuid() != 0:
            errors.append("Root access required")

        # Check dependencies
        for dep in info.dependencies:
            if not self._check_command_exists(dep):
                errors.append(f"Missing dependency: {dep}")

        return len(errors) == 0, errors

    def _check_command_exists(self, command: str) -> bool:
        """Check if command exists in system PATH"""
        try:
            subprocess.run(['which', command], capture_output=True, check=True)
            return True
        except subprocess.CalledProcessError:
            return False

    def _execute_command(self, command: List[str], timeout: int = 300) -> Dict[str, Any]:
        """Execute system command with proper error handling"""
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False
            )

            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "command": " ".join(command)
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Command timed out after {timeout} seconds",
                "stdout": "",
                "stderr": "Timeout",
                "command": " ".join(command)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "stdout": "",
                "stderr": str(e),
                "command": " ".join(command)
            }


class NetworkScannerPlugin(PluginInterface):
    """Enhanced network scanner with advanced nmap integration"""

    def get_info(self) -> PluginInfo:
        return PluginInfo(
            name="network_scanner",
            version="2.0",
            description="Advanced network scanning with nmap integration and XML parsing",
            author="Enhanced Agent Team",
            category="reconnaissance",
            requires_root=False,
            dependencies=["nmap"]
        )

    def execute(self, action: str, **kwargs) -> ScanResult:
        """Execute network scanning actions"""
        target = kwargs.get('target', '127.0.0.1')
        scan_type = kwargs.get('scan_type', 'basic')
        timestamp = datetime.now().isoformat()

        if action == "scan":
            return self._perform_scan(target, scan_type, timestamp)
        elif action == "discover":
            return self._network_discovery(target, timestamp)
        else:
            return ScanResult(
                timestamp=timestamp,
                tool_name="network_scanner",
                target=target,
                command=f"unknown action: {action}",
                success=False,
                raw_output="",
                parsed_data={"error": f"Unknown action: {action}"}
            )

    def _perform_scan(self, target: str, scan_type: str, timestamp: str) -> ScanResult:
        """Perform network scan"""
        scan_configs = {
            "basic": ["-sn"],
            "fast": ["-F", "-T4"],
            "comprehensive": ["-sS", "-sV", "-sC", "-O", "-A", "-T4"]
        }

        command = ["nmap"] + scan_configs.get(scan_type, ["-sn"]) + [target]
        result = self._execute_command(command, timeout=600)

        return ScanResult(
            timestamp=timestamp,
            tool_name="network_scanner",
            target=target,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data={"scan_type": scan_type},
            mitre_tactics=["reconnaissance", "discovery"]
        )

    def _network_discovery(self, target: str, timestamp: str) -> ScanResult:
        """Perform network discovery"""
        command = ["nmap", "-sn", target]
        result = self._execute_command(command)

        return ScanResult(
            timestamp=timestamp,
            tool_name="network_scanner",
            target=target,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data={"discovery_type": "ping_sweep"},
            mitre_tactics=["reconnaissance"]
        )


class PasswordAttackPlugin(PluginInterface):
    """Password attack tools integration"""

    def get_info(self) -> PluginInfo:
        return PluginInfo(
            name="password_attack",
            version="2.0",
            description="Password cracking with hashcat and John the Ripper",
            author="Enhanced Agent Team",
            category="credential_access",
            requires_root=False,
            dependencies=["hashcat", "john"]
        )

    def execute(self, action: str, **kwargs) -> ScanResult:
        """Execute password attack actions"""
        timestamp = datetime.now().isoformat()

        if action == "hashcat_crack":
            return self._hashcat_crack(kwargs, timestamp)
        elif action == "john_crack":
            return self._john_crack(kwargs, timestamp)
        else:
            return ScanResult(
                timestamp=timestamp,
                tool_name="password_attack",
                target=kwargs.get('target', 'N/A'),
                command=f"unknown action: {action}",
                success=False,
                raw_output="",
                parsed_data={"error": f"Unknown action: {action}"}
            )

    def _hashcat_crack(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform password cracking with hashcat"""
        hash_file = kwargs.get('hash_file', '')
        wordlist = kwargs.get('wordlist', '/usr/share/wordlists/rockyou.txt')

        if not hash_file:
            return ScanResult(
                timestamp=timestamp,
                tool_name="hashcat",
                target="N/A",
                command="hashcat (missing hash_file)",
                success=False,
                raw_output="",
                parsed_data={"error": "hash_file parameter required"}
            )

        command = ["hashcat", "-a", "0", "-m", "0", hash_file, wordlist, "--quiet"]
        result = self._execute_command(command, timeout=1800)

        return ScanResult(
            timestamp=timestamp,
            tool_name="hashcat",
            target=hash_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data={"attack_mode": "dictionary"},
            mitre_tactics=["credential_access"],
            risk_score=8.0 if result["success"] else 3.0
        )

    def _john_crack(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform password cracking with John the Ripper"""
        password_file = kwargs.get('password_file', '')

        if not password_file:
            return ScanResult(
                timestamp=timestamp,
                tool_name="john",
                target="N/A",
                command="john (missing password_file)",
                success=False,
                raw_output="",
                parsed_data={"error": "password_file parameter required"}
            )

        command = ["john", password_file]
        result = self._execute_command(command, timeout=1800)

        return ScanResult(
            timestamp=timestamp,
            tool_name="john",
            target=password_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data={"format": "auto"},
            mitre_tactics=["credential_access"],
            risk_score=9.0 if result["success"] else 3.0
        )


class EnhancedAutonomousAgent:
    """Enhanced autonomous agent with plugin architecture"""

    def __init__(self, model_name: str = "llama2", debug: bool = False):
        self.model_name = model_name
        self.debug = debug
        self.conversation_history = []

        # Setup logging
        logging.basicConfig(
            level=logging.DEBUG if debug else logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger("enhanced_agent")

        # Initialize plugins
        self.plugins = {
            "network_scanner": NetworkScannerPlugin(),
            "password_attack": PasswordAttackPlugin()
        }

        self.system_prompt = """You are an advanced autonomous penetration testing assistant.

Available capabilities:
- network_scanner: Advanced network scanning and discovery
- password_attack: Password cracking and hash analysis

You can execute actions using structured commands:
EXECUTE: <plugin_name> <action> <parameters>

Example: EXECUTE: network_scanner scan target=192.168.1.0/24

Always ask for confirmation before running potentially dangerous operations.
Provide clear explanations of what each action will do.
"""

    def execute_plugin_action(self, plugin_name: str, action: str, **kwargs) -> ScanResult:
        """Execute a plugin action"""
        if plugin_name not in self.plugins:
            return ScanResult(
                timestamp=datetime.now().isoformat(),
                tool_name=plugin_name,
                target=kwargs.get('target', 'N/A'),
                command=f"{plugin_name}:{action}",
                success=False,
                raw_output="",
                parsed_data={"error": f"Plugin not found: {plugin_name}"}
            )

        plugin = self.plugins[plugin_name]
        return plugin.execute(action, **kwargs)

    def chat(self, user_input: str) -> str:
        """Chat interface"""
        if not user_input.strip():
            return "Please provide a command or question."

        # Process structured commands
        if "EXECUTE:" in user_input:
            return self._process_execute_command(user_input)

        # For now, return help message
        return f"""Enhanced Autonomous Agent

Available commands:
- EXECUTE: network_scanner scan target=<target>
- EXECUTE: network_scanner discover target=<target>
- EXECUTE: password_attack hashcat_crack hash_file=<file>
- EXECUTE: password_attack john_crack password_file=<file>

Example:
EXECUTE: network_scanner scan target=192.168.1.1

Current request: {user_input}
Please use the EXECUTE: format for now.
"""

    def _process_execute_command(self, command: str) -> str:
        """Process EXECUTE command"""
        try:
            parts = command.replace("EXECUTE:", "").strip().split()
            if len(parts) < 2:
                return "Invalid EXECUTE format. Use: EXECUTE: <plugin> <action> <params>"

            plugin_name = parts[0]
            action = parts[1]

            # Parse parameters
            kwargs = {}
            for part in parts[2:]:
                if '=' in part:
                    key, value = part.split('=', 1)
                    kwargs[key] = value

            result = self.execute_plugin_action(plugin_name, action, **kwargs)

            status = "✅ SUCCESS" if result.success else "❌ FAILED"
            return f"""{status} - {result.tool_name}

Target: {result.target}
Command: {result.command}
Risk Score: {result.risk_score}/10
MITRE Tactics: {', '.join(result.mitre_tactics or [])}

Output:
{result.raw_output[:500]}...

Parsed Data:
{json.dumps(result.parsed_data, indent=2)}
"""

        except Exception as e:
            return f"❌ Command processing error: {e}"

    def interactive_mode(self):
        """Interactive mode"""
        print("🤖 Enhanced Autonomous Agent - Phase 1")
        print("Plugin-based architecture with advanced capabilities")
        print("Type your commands or 'exit' to quit")
        print("-" * 50)

        while True:
            try:
                user_input = input("\n[Agent] ").strip()

                if user_input.lower() in ['exit', 'quit']:
                    print("Goodbye!")
                    break

                if not user_input:
                    continue

                response = self.chat(user_input)
                print(response)

            except KeyboardInterrupt:
                print("\nOperation cancelled. Type 'exit' to quit.")
            except Exception as e:
                print(f"Error: {e}")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Enhanced Autonomous Agent for Kali Linux")
    parser.add_argument("--model", default="llama2", help="Ollama model to use")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--execute", nargs="+", help="Execute command directly")

    args = parser.parse_args()

    try:
        agent = EnhancedAutonomousAgent(model_name=args.model, debug=args.debug)

        if args.execute:
            # Direct execution
            command = "EXECUTE: " + " ".join(args.execute)
            result = agent.chat(command)
            print(result)
        else:
            # Interactive mode
            agent.interactive_mode()

    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
