#!/usr/bin/env python3
"""
Enhanced Autonomous Agent for Kali Linux with Ollama Integration
Plugin-based architecture with comprehensive security tool support
Created for advanced penetration testing and security automation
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
    print(f"Installing required modules: {e.name}")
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
        elif action == "service_scan":
            return self._service_scan(target, timestamp)
        elif action == "vulnerability_scan":
            return self._vulnerability_scan(target, timestamp)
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
        """Perform network scan with XML output parsing"""
        output_file = f"/tmp/nmap_scan_{int(time.time())}.xml"

        scan_configs = {
            "basic": ["-sn"],  # Host discovery
            "fast": ["-F", "-T4"],  # Fast port scan
            "comprehensive": ["-sS", "-sV", "-sC", "-O", "-A", "-T4"],  # Full scan
            "stealth": ["-sS", "-T1", "-f"],  # Stealth scan
            "udp": ["-sU", "--top-ports", "100"],  # UDP scan
            "os_detection": ["-O", "-v"],  # OS detection
        }

        command = ["nmap"] + scan_configs.get(scan_type, ["-sn"]) + ["-oX", output_file, target]

        result = self._execute_command(command, timeout=600)  # 10 minute timeout

        # Parse XML output
        parsed_data = {}
        if result["success"] and os.path.exists(output_file):
            parsed_data = self._parse_nmap_xml(output_file)
            os.remove(output_file)  # Clean up

        # Map to MITRE ATT&CK
        mitre_tactics = ["reconnaissance", "discovery"] if result["success"] else []

        return ScanResult(
            timestamp=timestamp,
            tool_name="network_scanner",
            target=target,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=mitre_tactics,
            risk_score=self._calculate_risk_score(parsed_data)
        )

    def _parse_nmap_xml(self, xml_file: str) -> Dict[str, Any]:
        """Parse nmap XML output into structured data"""
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()

            parsed = {
                "scan_info": {
                    "args": root.get('args', ''),
                    "start_time": root.get('startstr', ''),
                    "version": root.get('version', '')
                },
                "hosts": []
            }

            for host_elem in root.findall('host'):
                host_data = {
                    "addresses": [],
                    "hostnames": [],
                    "status": "unknown",
                    "ports": [],
                    "os": {},
                    "services": []
                }

                # Extract addresses
                for addr in host_elem.findall('address'):
                    host_data["addresses"].append({
                        "addr": addr.get('addr'),
                        "addrtype": addr.get('addrtype')
                    })

                # Extract hostnames
                for hostname in host_elem.findall('hostnames/hostname'):
                    host_data["hostnames"].append({
                        "name": hostname.get('name'),
                        "type": hostname.get('type')
                    })

                # Extract status
                status = host_elem.find('status')
                if status is not None:
                    host_data["status"] = status.get('state')

                # Extract ports
                ports_elem = host_elem.find('ports')
                if ports_elem is not None:
                    for port in ports_elem.findall('port'):
                        port_data = {
                            "portid": port.get('portid'),
                            "protocol": port.get('protocol'),
                            "state": port.find('state').get('state') if port.find('state') is not None else 'unknown',
                            "service": {}
                        }

                        service = port.find('service')
                        if service is not None:
                            port_data["service"] = {
                                "name": service.get('name', ''),
                                "product": service.get('product', ''),
                                "version": service.get('version', ''),
                                "extrainfo": service.get('extrainfo', '')
                            }

                        host_data["ports"].append(port_data)

                # Extract OS detection
                os_elem = host_elem.find('os')
                if os_elem is not None:
                    osmatch = os_elem.find('osmatch')
                    if osmatch is not None:
                        host_data["os"] = {
                            "name": osmatch.get('name', ''),
                            "accuracy": osmatch.get('accuracy', '0')
                        }

                parsed["hosts"].append(host_data)

            return parsed

        except Exception as e:
            self.logger.error(f"Failed to parse nmap XML: {e}")
            return {"error": f"XML parsing failed: {e}"}

    def _network_discovery(self, target: str, timestamp: str) -> ScanResult:
        """Perform network discovery"""
        command = ["nmap", "-sn", "-PE", "-PP", "-PS80,443", "-PA3389", target]
        result = self._execute_command(command)

        parsed_data = {"discovery_type": "ping_sweep", "targets_found": []}
        if result["success"]:
            # Parse output for discovered hosts
            lines = result["stdout"].split('\n')
            for line in lines:
                if "Nmap scan report for" in line:
                    host = line.replace("Nmap scan report for ", "").strip()
                    parsed_data["targets_found"].append(host)

        return ScanResult(
            timestamp=timestamp,
            tool_name="network_scanner",
            target=target,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["reconnaissance"]
        )

    def _service_scan(self, target: str, timestamp: str) -> ScanResult:
        """Perform service detection scan"""
        command = ["nmap", "-sV", "-sC", "--script=default", target]
        result = self._execute_command(command, timeout=900)  # 15 minute timeout

        return ScanResult(
            timestamp=timestamp,
            tool_name="network_scanner",
            target=target,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data={"scan_type": "service_detection"},
            mitre_tactics=["reconnaissance", "discovery"]
        )

    def _vulnerability_scan(self, target: str, timestamp: str) -> ScanResult:
        """Perform vulnerability scan using nmap scripts"""
        command = ["nmap", "-sV", "--script=vuln", target]
        result = self._execute_command(command, timeout=1200)  # 20 minute timeout

        return ScanResult(
            timestamp=timestamp,
            tool_name="network_scanner",
            target=target,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data={"scan_type": "vulnerability_scan"},
            mitre_tactics=["reconnaissance", "discovery"],
            risk_score=5.0 if "VULNERABLE" in result["stdout"] else 2.0
        )

    def _calculate_risk_score(self, parsed_data: Dict[str, Any]) -> float:
        """Calculate risk score based on scan results"""
        if not parsed_data or "hosts" not in parsed_data:
            return 0.0

        score = 0.0
        for host in parsed_data["hosts"]:
            if host["status"] == "up":
                score += 1.0

            open_ports = [p for p in host.get("ports", []) if p.get("state") == "open"]
            score += len(open_ports) * 0.5

            # Higher risk for common vulnerable services
            for port in open_ports:
                service = port.get("service", {}).get("name", "")
                if service in ["ftp", "telnet", "smtp", "http", "pop3", "netbios-ssn", "microsoft-ds"]:
                    score += 2.0

        return min(score, 10.0)  # Cap at 10


class PasswordAttackPlugin(PluginInterface):
    """Password attack tools integration (hashcat, john)"""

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
        elif action == "generate_wordlist":
            return self._generate_wordlist(kwargs, timestamp)
        elif action == "hash_identify":
            return self._identify_hash(kwargs, timestamp)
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
        hash_mode = kwargs.get('hash_mode', '0')  # MD5 by default
        attack_mode = kwargs.get('attack_mode', '0')  # Dictionary attack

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

        # Check if wordlist exists
        if not os.path.exists(wordlist):
            wordlist = "/usr/share/wordlists/rockyou.txt"
            if not os.path.exists(wordlist):
                # Create a basic wordlist
                wordlist = "/tmp/basic_wordlist.txt"
                with open(wordlist, 'w') as f:
                    common_passwords = [
                        "password", "123456", "password123", "admin", "root",
                        "qwerty", "abc123", "Password1", "welcome", "login"
                    ]
                    f.write('\n'.join(common_passwords))

        command = [
            "hashcat", 
            "-a", attack_mode,
            "-m", hash_mode,
            hash_file,
            wordlist,
            "--potfile-disable",  # Don't save to potfile
            "--quiet"
        ]

        result = self._execute_command(command, timeout=1800)  # 30 minute timeout

        # Parse results
        parsed_data = {"attack_mode": attack_mode, "hash_mode": hash_mode, "cracked_hashes": []}
        if result["success"] and result["stdout"]:
            # Parse hashcat output for cracked passwords
            lines = result["stdout"].split('\n')
            for line in lines:
                if ':' in line and len(line.strip()) > 0:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        parsed_data["cracked_hashes"].append({
                            "hash": parts[0],
                            "password": parts[1]
                        })

        return ScanResult(
            timestamp=timestamp,
            tool_name="hashcat",
            target=hash_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["credential_access"],
            risk_score=8.0 if parsed_data["cracked_hashes"] else 3.0
        )

    def _john_crack(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform password cracking with John the Ripper"""
        password_file = kwargs.get('password_file', '')
        wordlist = kwargs.get('wordlist', '')
        format_type = kwargs.get('format', 'auto')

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

        command = ["john"]

        if wordlist and os.path.exists(wordlist):
            command.extend(["--wordlist=" + wordlist])

        if format_type != 'auto':
            command.extend(["--format=" + format_type])

        command.append(password_file)

        result = self._execute_command(command, timeout=1800)  # 30 minute timeout

        # Get results using john --show
        show_command = ["john", "--show", password_file]
        show_result = self._execute_command(show_command)

        parsed_data = {"format": format_type, "cracked_passwords": []}
        if show_result["success"]:
            lines = show_result["stdout"].split('\n')
            for line in lines:
                if ':' in line and 'password hashes cracked' not in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        parsed_data["cracked_passwords"].append({
                            "username": parts[0],
                            "password": parts[1]
                        })

        return ScanResult(
            timestamp=timestamp,
            tool_name="john",
            target=password_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"] + "\n" + show_result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["credential_access"],
            risk_score=9.0 if parsed_data["cracked_passwords"] else 3.0
        )

    def _generate_wordlist(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Generate custom wordlist using crunch"""
        min_length = kwargs.get('min_length', '6')
        max_length = kwargs.get('max_length', '8')
        charset = kwargs.get('charset', 'abcdefghijklmnopqrstuvwxyz0123456789')
        output_file = kwargs.get('output_file', '/tmp/generated_wordlist.txt')

        command = ["crunch", min_length, max_length, charset, "-o", output_file]
        result = self._execute_command(command, timeout=600)

        parsed_data = {
            "wordlist_file": output_file,
            "min_length": min_length,
            "max_length": max_length,
            "charset": charset
        }

        return ScanResult(
            timestamp=timestamp,
            tool_name="crunch",
            target="wordlist_generation",
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["credential_access"]
        )

    def _identify_hash(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Identify hash type using hashid"""
        hash_value = kwargs.get('hash', '')

        if not hash_value:
            return ScanResult(
                timestamp=timestamp,
                tool_name="hashid",
                target="N/A",
                command="hashid (missing hash)",
                success=False,
                raw_output="",
                parsed_data={"error": "hash parameter required"}
            )

        command = ["hashid", hash_value]
        result = self._execute_command(command)

        parsed_data = {"hash": hash_value, "possible_formats": []}
        if result["success"]:
            lines = result["stdout"].split('\n')
            for line in lines[1:]:  # Skip first line (header)
                if line.strip():
                    parsed_data["possible_formats"].append(line.strip())

        return ScanResult(
            timestamp=timestamp,
            tool_name="hashid",
            target=hash_value[:16] + "...",
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["credential_access"]
        )


class WirelessAttackPlugin(PluginInterface):
    """Wireless security testing with aircrack-ng and wifite"""

    def get_info(self) -> PluginInfo:
        return PluginInfo(
            name="wireless_attack",
            version="2.0",
            description="Wireless security testing with aircrack-ng suite and wifite",
            author="Enhanced Agent Team",
            category="wireless",
            requires_root=True,
            dependencies=["aircrack-ng", "airodump-ng", "airmon-ng", "wifite"]
        )

    def execute(self, action: str, **kwargs) -> ScanResult:
        """Execute wireless attack actions"""
        timestamp = datetime.now().isoformat()

        if action == "discover_networks":
            return self._discover_networks(kwargs, timestamp)
        elif action == "monitor_mode":
            return self._setup_monitor_mode(kwargs, timestamp)
        elif action == "capture_handshake":
            return self._capture_handshake(kwargs, timestamp)
        elif action == "crack_wpa":
            return self._crack_wpa(kwargs, timestamp)
        elif action == "wifite_attack":
            return self._wifite_attack(kwargs, timestamp)
        else:
            return ScanResult(
                timestamp=timestamp,
                tool_name="wireless_attack",
                target=kwargs.get('target', 'N/A'),
                command=f"unknown action: {action}",
                success=False,
                raw_output="",
                parsed_data={"error": f"Unknown action: {action}"}
            )

    def _discover_networks(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Discover wireless networks"""
        interface = kwargs.get('interface', 'wlan0')
        duration = kwargs.get('duration', '30')  # seconds

        # First check if interface exists
        check_cmd = ["iwconfig", interface]
        check_result = self._execute_command(check_cmd)

        if not check_result["success"]:
            return ScanResult(
                timestamp=timestamp,
                tool_name="iwconfig",
                target=interface,
                command=check_result["command"],
                success=False,
                raw_output=check_result["stderr"],
                parsed_data={"error": f"Interface {interface} not found"}
            )

        # Set up monitor mode temporarily for scanning
        output_file = f"/tmp/wireless_scan_{int(time.time())}"

        command = [
            "timeout", duration,
            "airodump-ng", 
            interface,
            "-w", output_file,
            "--output-format", "csv"
        ]

        result = self._execute_command(command, timeout=int(duration) + 10)

        # Parse CSV output if available
        parsed_data = {"networks": [], "clients": []}
        csv_file = output_file + "-01.csv"

        if os.path.exists(csv_file):
            try:
                with open(csv_file, 'r') as f:
                    content = f.read()
                    # CSV has two sections: APs and clients
                    if 'Station MAC' in content:
                        sections = content.split('Station MAC')
                        ap_data = sections[0]
                        client_data = sections[1] if len(sections) > 1 else ""

                        # Parse AP data
                        ap_lines = ap_data.strip().split('\n')[1:]  # Skip header
                        for line in ap_lines:
                            if line.strip() and not line.startswith('BSSID'):
                                fields = line.split(', ')
                                if len(fields) >= 14:
                                    parsed_data["networks"].append({
                                        "bssid": fields[0],
                                        "power": fields[8],
                                        "beacons": fields[9],
                                        "channel": fields[3],
                                        "essid": fields[13].strip()
                                    })

                os.remove(csv_file)  # Cleanup
            except Exception as e:
                self.logger.error(f"Failed to parse wireless scan results: {e}")

        return ScanResult(
            timestamp=timestamp,
            tool_name="airodump-ng",
            target=interface,
            command=result["command"],
            success=result["returncode"] in [0, 124],  # 124 is timeout exit code
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["reconnaissance", "discovery"]
        )

    def _setup_monitor_mode(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Set up monitor mode on wireless interface"""
        interface = kwargs.get('interface', 'wlan0')

        # Kill processes that might interfere
        kill_cmd = ["airmon-ng", "check", "kill"]
        kill_result = self._execute_command(kill_cmd)

        # Start monitor mode
        command = ["airmon-ng", "start", interface]
        result = self._execute_command(command)

        parsed_data = {"original_interface": interface, "monitor_interface": interface + "mon"}

        return ScanResult(
            timestamp=timestamp,
            tool_name="airmon-ng",
            target=interface,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["collection"]
        )

    def _capture_handshake(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Capture WPA handshake"""
        interface = kwargs.get('interface', 'wlan0mon')
        bssid = kwargs.get('bssid', '')
        channel = kwargs.get('channel', '6')
        duration = kwargs.get('duration', '60')

        if not bssid:
            return ScanResult(
                timestamp=timestamp,
                tool_name="airodump-ng",
                target="N/A",
                command="capture_handshake (missing bssid)",
                success=False,
                raw_output="",
                parsed_data={"error": "bssid parameter required"}
            )

        output_file = f"/tmp/handshake_{int(time.time())}"

        command = [
            "timeout", duration,
            "airodump-ng",
            "-c", channel,
            "--bssid", bssid,
            "-w", output_file,
            interface
        ]

        result = self._execute_command(command, timeout=int(duration) + 10)

        # Check if handshake was captured
        cap_file = output_file + "-01.cap"
        parsed_data = {"bssid": bssid, "channel": channel, "handshake_captured": False}

        if os.path.exists(cap_file):
            # Check for handshake using aircrack-ng
            check_cmd = ["aircrack-ng", cap_file]
            check_result = self._execute_command(check_cmd, timeout=30)

            if "handshake" in check_result["stdout"].lower():
                parsed_data["handshake_captured"] = True
                parsed_data["cap_file"] = cap_file
            else:
                os.remove(cap_file)  # Remove if no handshake

        return ScanResult(
            timestamp=timestamp,
            tool_name="airodump-ng",
            target=bssid,
            command=result["command"],
            success=result["returncode"] in [0, 124] and parsed_data["handshake_captured"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["collection"],
            risk_score=6.0 if parsed_data["handshake_captured"] else 2.0
        )

    def _crack_wpa(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Crack WPA handshake using wordlist"""
        cap_file = kwargs.get('cap_file', '')
        wordlist = kwargs.get('wordlist', '/usr/share/wordlists/rockyou.txt')
        bssid = kwargs.get('bssid', '')

        if not cap_file or not os.path.exists(cap_file):
            return ScanResult(
                timestamp=timestamp,
                tool_name="aircrack-ng",
                target="N/A",
                command="crack_wpa (missing or invalid cap_file)",
                success=False,
                raw_output="",
                parsed_data={"error": "Valid cap_file parameter required"}
            )

        command = ["aircrack-ng", "-w", wordlist]
        if bssid:
            command.extend(["-b", bssid])
        command.append(cap_file)

        result = self._execute_command(command, timeout=3600)  # 1 hour timeout

        # Parse results
        parsed_data = {"cap_file": cap_file, "wordlist": wordlist, "password_found": False}

        if result["success"] and "KEY FOUND!" in result["stdout"]:
            # Extract the found password
            lines = result["stdout"].split('\n')
            for line in lines:
                if "KEY FOUND!" in line:
                    # Format: "KEY FOUND! [ password_here ]"
                    start = line.find('[') + 1
                    end = line.find(']')
                    if start > 0 and end > start:
                        password = line[start:end].strip()
                        parsed_data["password"] = password
                        parsed_data["password_found"] = True
                    break

        return ScanResult(
            timestamp=timestamp,
            tool_name="aircrack-ng",
            target=cap_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["credential_access"],
            risk_score=10.0 if parsed_data["password_found"] else 4.0
        )

    def _wifite_attack(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Automated wireless attack using wifite"""
        interface = kwargs.get('interface', 'wlan0')
        target_essid = kwargs.get('essid', '')
        attack_type = kwargs.get('attack_type', 'all')  # all, wep, wpa

        command = ["wifite", "--interface", interface]

        if target_essid:
            command.extend(["--essid", target_essid])

        if attack_type == "wep":
            command.append("--wep")
        elif attack_type == "wpa":
            command.append("--wpa")

        # Add some reasonable limits
        command.extend([
            "--clients-only",  # Only attack networks with clients
            "--timeout", "300"  # 5 minute timeout per network
        ])

        result = self._execute_command(command, timeout=1800)  # 30 minute total timeout

        parsed_data = {"attack_type": attack_type, "networks_attacked": 0, "successful_attacks": []}

        if result["success"]:
            # Parse wifite output for successful attacks
            lines = result["stdout"].split('\n')
            for line in lines:
                if "handshake captured" in line.lower() or "key found" in line.lower():
                    parsed_data["successful_attacks"].append(line.strip())

        return ScanResult(
            timestamp=timestamp,
            tool_name="wifite",
            target=target_essid or "auto",
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["credential_access", "lateral_movement"],
            risk_score=8.0 if parsed_data["successful_attacks"] else 3.0
        )


# Continue with the rest of the enhanced agent in the next code block...
