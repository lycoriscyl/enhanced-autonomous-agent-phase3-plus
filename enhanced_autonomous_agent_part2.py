
class ForensicsPlugin(PluginInterface):
    """Digital forensics with volatility and sleuthkit"""

    def get_info(self) -> PluginInfo:
        return PluginInfo(
            name="forensics",
            version="2.0",
            description="Digital forensics analysis with volatility and sleuthkit",
            author="Enhanced Agent Team",
            category="forensics",
            requires_root=False,
            dependencies=["volatility", "vol.py", "fls", "istat", "mmls"]
        )

    def execute(self, action: str, **kwargs) -> ScanResult:
        """Execute forensics actions"""
        timestamp = datetime.now().isoformat()

        if action == "memory_analysis":
            return self._memory_analysis(kwargs, timestamp)
        elif action == "filesystem_analysis":
            return self._filesystem_analysis(kwargs, timestamp)
        elif action == "timeline_analysis":
            return self._timeline_analysis(kwargs, timestamp)
        elif action == "process_analysis":
            return self._process_analysis(kwargs, timestamp)
        elif action == "network_connections":
            return self._network_connections(kwargs, timestamp)
        else:
            return ScanResult(
                timestamp=timestamp,
                tool_name="forensics",
                target=kwargs.get('target', 'N/A'),
                command=f"unknown action: {action}",
                success=False,
                raw_output="",
                parsed_data={"error": f"Unknown action: {action}"}
            )

    def _memory_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Analyze memory dump with volatility"""
        image_file = kwargs.get('image_file', '')
        profile = kwargs.get('profile', 'Win7SP1x64')  # Default profile
        plugin = kwargs.get('plugin', 'pslist')

        if not image_file or not os.path.exists(image_file):
            return ScanResult(
                timestamp=timestamp,
                tool_name="volatility",
                target="N/A",
                command="volatility (missing or invalid image_file)",
                success=False,
                raw_output="",
                parsed_data={"error": "Valid image_file parameter required"}
            )

        # Try volatility 3 first, then fall back to volatility 2
        vol3_command = ["vol.py", "-f", image_file, plugin]
        vol2_command = ["volatility", "-f", image_file, "--profile=" + profile, plugin]

        # Try volatility 3 first
        result = self._execute_command(vol3_command, timeout=1800)

        if not result["success"]:
            # Fall back to volatility 2
            result = self._execute_command(vol2_command, timeout=1800)

        parsed_data = self._parse_volatility_output(result["stdout"], plugin)

        return ScanResult(
            timestamp=timestamp,
            tool_name="volatility",
            target=image_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["collection", "discovery"],
            risk_score=self._calculate_forensics_risk_score(parsed_data, plugin)
        )

    def _filesystem_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Analyze filesystem with sleuthkit"""
        image_file = kwargs.get('image_file', '')
        analysis_type = kwargs.get('analysis_type', 'list_files')  # list_files, deleted_files, metadata

        if not image_file or not os.path.exists(image_file):
            return ScanResult(
                timestamp=timestamp,
                tool_name="sleuthkit",
                target="N/A",
                command="sleuthkit (missing or invalid image_file)",
                success=False,
                raw_output="",
                parsed_data={"error": "Valid image_file parameter required"}
            )

        if analysis_type == "list_files":
            command = ["fls", "-r", image_file]
        elif analysis_type == "deleted_files":
            command = ["fls", "-d", "-r", image_file]
        elif analysis_type == "metadata":
            command = ["mmls", image_file]
        else:
            command = ["fls", "-r", image_file]

        result = self._execute_command(command, timeout=900)

        parsed_data = {
            "analysis_type": analysis_type,
            "files_found": [],
            "deleted_files": [],
            "partitions": []
        }

        if result["success"]:
            if analysis_type in ["list_files", "deleted_files"]:
                lines = result["stdout"].split('\n')
                for line in lines:
                    if line.strip() and not line.startswith('fls:'):
                        parts = line.split()
                        if len(parts) >= 2:
                            file_info = {
                                "type": parts[0],
                                "inode": parts[1] if len(parts) > 1 else "",
                                "name": " ".join(parts[2:]) if len(parts) > 2 else ""
                            }
                            if analysis_type == "deleted_files" and "*" in line:
                                parsed_data["deleted_files"].append(file_info)
                            else:
                                parsed_data["files_found"].append(file_info)

            elif analysis_type == "metadata":
                lines = result["stdout"].split('\n')
                for line in lines:
                    if ":" in line and any(x in line for x in ["NTFS", "FAT", "EXT", "HFS"]):
                        parsed_data["partitions"].append(line.strip())

        return ScanResult(
            timestamp=timestamp,
            tool_name="sleuthkit",
            target=image_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["collection", "discovery"]
        )

    def _timeline_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Create filesystem timeline"""
        image_file = kwargs.get('image_file', '')
        output_file = kwargs.get('output_file', f'/tmp/timeline_{int(time.time())}.csv')

        if not image_file:
            return ScanResult(
                timestamp=timestamp,
                tool_name="fls",
                target="N/A",
                command="timeline (missing image_file)",
                success=False,
                raw_output="",
                parsed_data={"error": "image_file parameter required"}
            )

        command = ["fls", "-m", "/", "-r", image_file]
        result = self._execute_command(command, timeout=1200)

        parsed_data = {"timeline_file": output_file, "entries_count": 0}

        if result["success"]:
            # Save timeline to file
            with open(output_file, 'w') as f:
                f.write(result["stdout"])

            # Count entries
            entries = len([line for line in result["stdout"].split('\n') if line.strip()])
            parsed_data["entries_count"] = entries

        return ScanResult(
            timestamp=timestamp,
            tool_name="fls",
            target=image_file,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["collection"]
        )

    def _process_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Analyze processes in memory dump"""
        image_file = kwargs.get('image_file', '')
        profile = kwargs.get('profile', 'Win7SP1x64')

        # Use pslist plugin for process analysis
        result = self._memory_analysis({
            'image_file': image_file,
            'profile': profile,
            'plugin': 'pslist'
        }, timestamp)

        # Enhance with additional process information
        if result.success:
            result.mitre_tactics = ["discovery", "collection"]
            result.risk_score = self._calculate_process_risk_score(result.parsed_data)

        return result

    def _network_connections(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Analyze network connections in memory dump"""
        image_file = kwargs.get('image_file', '')
        profile = kwargs.get('profile', 'Win7SP1x64')

        # Use netscan plugin for network analysis
        result = self._memory_analysis({
            'image_file': image_file,
            'profile': profile,
            'plugin': 'netscan'
        }, timestamp)

        if result.success:
            result.mitre_tactics = ["command_and_control", "discovery"]
            result.risk_score = self._calculate_network_risk_score(result.parsed_data)

        return result

    def _parse_volatility_output(self, output: str, plugin: str) -> Dict[str, Any]:
        """Parse volatility output based on plugin type"""
        parsed = {"plugin": plugin, "results": []}

        if not output:
            return parsed

        lines = output.split('\n')

        if plugin == "pslist":
            # Parse process list
            for line in lines:
                if line.strip() and not line.startswith('Offset') and not line.startswith('---'):
                    fields = line.split()
                    if len(fields) >= 4:
                        parsed["results"].append({
                            "name": fields[0] if fields else "",
                            "pid": fields[1] if len(fields) > 1 else "",
                            "ppid": fields[2] if len(fields) > 2 else "",
                            "threads": fields[3] if len(fields) > 3 else "",
                            "offset": fields[4] if len(fields) > 4 else ""
                        })

        elif plugin == "netscan":
            # Parse network connections
            for line in lines:
                if line.strip() and "TCP" in line or "UDP" in line:
                    fields = line.split()
                    if len(fields) >= 5:
                        parsed["results"].append({
                            "protocol": fields[1] if len(fields) > 1 else "",
                            "local_addr": fields[2] if len(fields) > 2 else "",
                            "foreign_addr": fields[3] if len(fields) > 3 else "",
                            "state": fields[4] if len(fields) > 4 else "",
                            "pid": fields[5] if len(fields) > 5 else ""
                        })

        elif plugin == "cmdline":
            # Parse command lines
            current_entry = {}
            for line in lines:
                if line.startswith("Command line"):
                    if current_entry:
                        parsed["results"].append(current_entry)
                    current_entry = {"cmdline": line.replace("Command line : ", "")}
                elif line.startswith("PID"):
                    current_entry["pid"] = line.replace("PID: ", "")
                elif line.startswith("Process"):
                    current_entry["process"] = line.replace("Process: ", "")

            if current_entry:
                parsed["results"].append(current_entry)

        return parsed

    def _calculate_forensics_risk_score(self, parsed_data: Dict[str, Any], plugin: str) -> float:
        """Calculate risk score based on forensics findings"""
        if not parsed_data.get("results"):
            return 0.0

        risk_score = 0.0
        results = parsed_data["results"]

        if plugin == "pslist":
            # Higher risk for suspicious processes
            suspicious_processes = ["cmd.exe", "powershell.exe", "nc.exe", "netcat.exe", "mimikatz.exe"]
            for result in results:
                if any(susp in result.get("name", "").lower() for susp in suspicious_processes):
                    risk_score += 2.0

        elif plugin == "netscan":
            # Higher risk for external connections
            for result in results:
                foreign_addr = result.get("foreign_addr", "")
                if foreign_addr and not any(private in foreign_addr for private in ["127.", "192.168.", "10.", "172."]):
                    risk_score += 1.5

        return min(risk_score, 10.0)

    def _calculate_process_risk_score(self, parsed_data: Dict[str, Any]) -> float:
        """Calculate risk score for process analysis"""
        return self._calculate_forensics_risk_score(parsed_data, "pslist")

    def _calculate_network_risk_score(self, parsed_data: Dict[str, Any]) -> float:
        """Calculate risk score for network analysis"""
        return self._calculate_forensics_risk_score(parsed_data, "netscan")


class WebApplicationPlugin(PluginInterface):
    """Web application security testing"""

    def get_info(self) -> PluginInfo:
        return PluginInfo(
            name="web_application",
            version="2.0",
            description="Web application security testing with multiple tools",
            author="Enhanced Agent Team",
            category="web_application",
            requires_root=False,
            dependencies=["nikto", "sqlmap", "dirb", "gobuster"]
        )

    def execute(self, action: str, **kwargs) -> ScanResult:
        """Execute web application testing actions"""
        timestamp = datetime.now().isoformat()

        if action == "vulnerability_scan":
            return self._vulnerability_scan(kwargs, timestamp)
        elif action == "sql_injection":
            return self._sql_injection_test(kwargs, timestamp)
        elif action == "directory_bruteforce":
            return self._directory_bruteforce(kwargs, timestamp)
        elif action == "comprehensive_scan":
            return self._comprehensive_web_scan(kwargs, timestamp)
        else:
            return ScanResult(
                timestamp=timestamp,
                tool_name="web_application",
                target=kwargs.get('target', 'N/A'),
                command=f"unknown action: {action}",
                success=False,
                raw_output="",
                parsed_data={"error": f"Unknown action: {action}"}
            )

    def _vulnerability_scan(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform web vulnerability scan with nikto"""
        target_url = kwargs.get('url', '')
        port = kwargs.get('port', '80')
        ssl = kwargs.get('ssl', False)

        if not target_url:
            return ScanResult(
                timestamp=timestamp,
                tool_name="nikto",
                target="N/A",
                command="nikto (missing url)",
                success=False,
                raw_output="",
                parsed_data={"error": "url parameter required"}
            )

        command = ["nikto", "-h", target_url]

        if ssl:
            command.extend(["-ssl"])

        if port != '80':
            command.extend(["-p", port])

        # Add output format for easier parsing
        output_file = f"/tmp/nikto_scan_{int(time.time())}.xml"
        command.extend(["-Format", "xml", "-output", output_file])

        result = self._execute_command(command, timeout=1800)

        # Parse XML output
        parsed_data = self._parse_nikto_xml(output_file)
        if os.path.exists(output_file):
            os.remove(output_file)  # Cleanup

        return ScanResult(
            timestamp=timestamp,
            tool_name="nikto",
            target=target_url,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["reconnaissance", "discovery"],
            risk_score=self._calculate_web_risk_score(parsed_data)
        )

    def _sql_injection_test(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Test for SQL injection vulnerabilities"""
        target_url = kwargs.get('url', '')
        data = kwargs.get('data', '')  # POST data
        cookie = kwargs.get('cookie', '')
        level = kwargs.get('level', '1')  # SQLMap level
        risk = kwargs.get('risk', '1')  # SQLMap risk

        if not target_url:
            return ScanResult(
                timestamp=timestamp,
                tool_name="sqlmap",
                target="N/A",
                command="sqlmap (missing url)",
                success=False,
                raw_output="",
                parsed_data={"error": "url parameter required"}
            )

        command = [
            "sqlmap", 
            "-u", target_url,
            "--level", level,
            "--risk", risk,
            "--batch",  # Non-interactive
            "--random-agent"
        ]

        if data:
            command.extend(["--data", data])

        if cookie:
            command.extend(["--cookie", cookie])

        result = self._execute_command(command, timeout=1800)

        # Parse SQLMap output
        parsed_data = self._parse_sqlmap_output(result["stdout"])

        return ScanResult(
            timestamp=timestamp,
            tool_name="sqlmap",
            target=target_url,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["initial_access", "discovery"],
            risk_score=10.0 if parsed_data.get("vulnerable") else 2.0
        )

    def _directory_bruteforce(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform directory bruteforce"""
        target_url = kwargs.get('url', '')
        wordlist = kwargs.get('wordlist', '/usr/share/wordlists/dirb/common.txt')
        extensions = kwargs.get('extensions', 'php,html,txt,js')

        if not target_url:
            return ScanResult(
                timestamp=timestamp,
                tool_name="dirb",
                target="N/A",
                command="dirb (missing url)",
                success=False,
                raw_output="",
                parsed_data={"error": "url parameter required"}
            )

        # Use gobuster if available, otherwise dirb
        if self._check_command_exists("gobuster"):
            command = [
                "gobuster", "dir",
                "-u", target_url,
                "-w", wordlist,
                "-x", extensions,
                "-q"  # Quiet mode
            ]
        else:
            command = ["dirb", target_url, wordlist]

        result = self._execute_command(command, timeout=900)

        # Parse directory bruteforce results
        parsed_data = self._parse_directory_results(result["stdout"], "gobuster" if "gobuster" in result["command"] else "dirb")

        return ScanResult(
            timestamp=timestamp,
            tool_name="gobuster" if "gobuster" in result["command"] else "dirb",
            target=target_url,
            command=result["command"],
            success=result["success"],
            raw_output=result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["reconnaissance", "discovery"],
            risk_score=len(parsed_data.get("found_directories", [])) * 0.5
        )

    def _comprehensive_web_scan(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform comprehensive web application scan"""
        target_url = kwargs.get('url', '')

        if not target_url:
            return ScanResult(
                timestamp=timestamp,
                tool_name="comprehensive_scan",
                target="N/A",
                command="comprehensive scan (missing url)",
                success=False,
                raw_output="",
                parsed_data={"error": "url parameter required"}
            )

        # Perform multiple scans
        results = {
            "vulnerability_scan": self._vulnerability_scan(kwargs, timestamp),
            "directory_scan": self._directory_bruteforce(kwargs, timestamp),
            "sql_injection": self._sql_injection_test(kwargs, timestamp)
        }

        # Combine results
        combined_output = []
        combined_data = {"scan_types": [], "total_findings": 0}
        overall_success = True

        for scan_type, scan_result in results.items():
            combined_output.append(f"=== {scan_type.upper()} ===")
            combined_output.append(scan_result.raw_output)
            combined_output.append("")

            combined_data["scan_types"].append({
                "type": scan_type,
                "success": scan_result.success,
                "findings": len(scan_result.parsed_data.get("results", [])),
                "risk_score": scan_result.risk_score
            })

            combined_data["total_findings"] += len(scan_result.parsed_data.get("results", []))

            if not scan_result.success:
                overall_success = False

        return ScanResult(
            timestamp=timestamp,
            tool_name="comprehensive_web_scan",
            target=target_url,
            command="multiple web security tools",
            success=overall_success,
            raw_output="\n".join(combined_output),
            parsed_data=combined_data,
            mitre_tactics=["reconnaissance", "discovery", "initial_access"],
            risk_score=max([r.risk_score for r in results.values()])
        )

    def _parse_nikto_xml(self, xml_file: str) -> Dict[str, Any]:
        """Parse nikto XML output"""
        parsed = {"vulnerabilities": [], "scan_info": {}}

        if not os.path.exists(xml_file):
            return parsed

        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()

            for item in root.findall('.//item'):
                vuln = {
                    "id": item.get('id', ''),
                    "method": item.get('method', ''),
                    "description": item.text if item.text else '',
                    "uri": item.get('uri', '')
                }
                parsed["vulnerabilities"].append(vuln)

            # Get scan statistics
            scandetails = root.find('.//scandetails')
            if scandetails is not None:
                parsed["scan_info"] = {
                    "sitename": scandetails.get('sitename', ''),
                    "hostheader": scandetails.get('hostheader', ''),
                    "errors": scandetails.get('errors', '0'),
                    "checks": scandetails.get('checks', '0')
                }

        except Exception as e:
            self.logger.error(f"Failed to parse nikto XML: {e}")
            parsed = {"error": f"XML parsing failed: {e}"}

        return parsed

    def _parse_sqlmap_output(self, output: str) -> Dict[str, Any]:
        """Parse SQLMap output"""
        parsed = {"vulnerable": False, "databases": [], "tables": [], "injection_points": []}

        if not output:
            return parsed

        lines = output.split('\n')

        for line in lines:
            line = line.strip()

            if "vulnerable" in line.lower() and "parameter" in line.lower():
                parsed["vulnerable"] = True
                parsed["injection_points"].append(line)

            elif "available databases" in line.lower():
                parsed["vulnerable"] = True

            elif line.startswith('[') and "database" in line.lower():
                # Extract database names
                if ":" in line:
                    db_name = line.split(":")[-1].strip()
                    if db_name not in parsed["databases"]:
                        parsed["databases"].append(db_name)

        return parsed

    def _parse_directory_results(self, output: str, tool: str) -> Dict[str, Any]:
        """Parse directory bruteforce results"""
        parsed = {"found_directories": [], "found_files": []}

        if not output:
            return parsed

        lines = output.split('\n')

        if tool == "gobuster":
            for line in lines:
                if line.strip() and " (Status: " in line:
                    parts = line.split(" (Status: ")
                    if len(parts) >= 2:
                        path = parts[0].strip()
                        status_info = parts[1].strip()

                        entry = {"path": path, "status": status_info}

                        if path.endswith('/'):
                            parsed["found_directories"].append(entry)
                        else:
                            parsed["found_files"].append(entry)

        elif tool == "dirb":
            for line in lines:
                if line.strip() and ("==> DIRECTORY:" in line or "+" in line):
                    if "==> DIRECTORY:" in line:
                        directory = line.replace("==> DIRECTORY:", "").strip()
                        parsed["found_directories"].append({"path": directory})
                    elif "+" in line and "CODE:" in line:
                        # Parse file entries
                        parsed["found_files"].append({"path": line.strip()})

        return parsed

    def _calculate_web_risk_score(self, parsed_data: Dict[str, Any]) -> float:
        """Calculate risk score for web vulnerabilities"""
        if not parsed_data:
            return 0.0

        risk_score = 0.0

        if "vulnerabilities" in parsed_data:
            vuln_count = len(parsed_data["vulnerabilities"])
            risk_score += vuln_count * 1.5

            # Higher risk for specific vulnerability types
            for vuln in parsed_data["vulnerabilities"]:
                desc = vuln.get("description", "").lower()
                if any(high_risk in desc for high_risk in ["sql injection", "xss", "directory traversal", "remote code"]):
                    risk_score += 3.0

        return min(risk_score, 10.0)
