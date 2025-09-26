
class PluginManager:
    """Dynamic plugin discovery and management system"""

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.plugins: Dict[str, PluginInterface] = {}
        self.kali_tools: Dict[str, str] = {}
        self.logger = logging.getLogger("plugin_manager")

        # Initialize plugins
        self._discover_plugins()
        self._discover_kali_tools()

    def _discover_plugins(self):
        """Discover and load built-in plugins"""
        plugin_classes = [
            NetworkScannerPlugin,
            PasswordAttackPlugin,
            WirelessAttackPlugin,
            ForensicsPlugin,
            WebApplicationPlugin
        ]

        for plugin_class in plugin_classes:
            try:
                plugin = plugin_class(self.config)
                is_valid, errors = plugin.validate_requirements()

                if is_valid:
                    info = plugin.get_info()
                    self.plugins[info.name] = plugin
                    self.logger.info(f"Loaded plugin: {info.name} v{info.version}")
                else:
                    self.logger.warning(f"Plugin {plugin_class.__name__} validation failed: {errors}")

            except Exception as e:
                self.logger.error(f"Failed to load plugin {plugin_class.__name__}: {e}")

    def _discover_kali_tools(self):
        """Discover available Kali Linux tools"""
        tool_paths = ['/usr/bin', '/usr/sbin', '/bin', '/sbin']

        # Known Kali tools and their categories
        known_tools = {
            # Network Tools
            'nmap': 'network_scanner',
            'masscan': 'network_scanner',
            'zmap': 'network_scanner',
            'netdiscover': 'network_scanner',

            # Web Application Tools
            'nikto': 'web_application',
            'sqlmap': 'web_application',
            'dirb': 'web_application',
            'gobuster': 'web_application',
            'wpscan': 'web_application',
            'burpsuite': 'web_application',

            # Password Tools
            'hashcat': 'password_attack',
            'john': 'password_attack',
            'hydra': 'password_attack',
            'medusa': 'password_attack',
            'crunch': 'password_attack',
            'cewl': 'password_attack',

            # Wireless Tools
            'aircrack-ng': 'wireless_attack',
            'airodump-ng': 'wireless_attack',
            'airmon-ng': 'wireless_attack',
            'wifite': 'wireless_attack',
            'kismet': 'wireless_attack',
            'reaver': 'wireless_attack',

            # Forensics Tools
            'volatility': 'forensics',
            'sleuthkit': 'forensics',
            'autopsy': 'forensics',
            'binwalk': 'forensics',
            'foremost': 'forensics',

            # Exploitation Tools
            'msfconsole': 'exploitation',
            'msfvenom': 'exploitation',
            'metasploit': 'exploitation',
            'searchsploit': 'exploitation',

            # Social Engineering
            'setoolkit': 'social_engineering',
            'maltego': 'social_engineering',

            # Information Gathering
            'whois': 'information_gathering',
            'dnsrecon': 'information_gathering',
            'theharvester': 'information_gathering',
            'shodan': 'information_gathering'
        }

        for tool_name, category in known_tools.items():
            for path in tool_paths:
                tool_path = os.path.join(path, tool_name)
                if os.path.exists(tool_path) and os.access(tool_path, os.X_OK):
                    self.kali_tools[tool_name] = {
                        'path': tool_path,
                        'category': category,
                        'available': True
                    }
                    break

        self.logger.info(f"Discovered {len(self.kali_tools)} Kali tools")

    def get_plugin(self, name: str) -> Optional[PluginInterface]:
        """Get plugin by name"""
        return self.plugins.get(name)

    def list_plugins(self) -> Dict[str, PluginInfo]:
        """List all available plugins"""
        return {name: plugin.get_info() for name, plugin in self.plugins.items()}

    def list_kali_tools(self) -> Dict[str, Dict[str, Any]]:
        """List discovered Kali tools"""
        return self.kali_tools

    def get_tools_by_category(self, category: str) -> List[str]:
        """Get tools by category"""
        return [tool for tool, info in self.kali_tools.items() if info['category'] == category]


class MITREAttackIntegration:
    """MITRE ATT&CK framework integration"""

    def __init__(self):
        self.logger = logging.getLogger("mitre_attack")
        self.techniques_db = self._load_attack_data()

    def _load_attack_data(self) -> Dict[str, Any]:
        """Load MITRE ATT&CK data"""
        # Simplified mapping for demonstration
        # In production, this would load from the official STIX data
        return {
            "reconnaissance": {
                "T1595": "Active Scanning",
                "T1590": "Gather Victim Network Information",
                "T1589": "Gather Victim Identity Information"
            },
            "discovery": {
                "T1083": "File and Directory Discovery",
                "T1057": "Process Discovery",
                "T1018": "Remote System Discovery",
                "T1049": "System Network Connections Discovery"
            },
            "credential_access": {
                "T1110": "Brute Force",
                "T1555": "Credentials from Password Stores",
                "T1003": "OS Credential Dumping"
            },
            "collection": {
                "T1005": "Data from Local System",
                "T1039": "Data from Network Shared Drive",
                "T1025": "Data from Removable Media"
            },
            "initial_access": {
                "T1190": "Exploit Public-Facing Application",
                "T1566": "Phishing",
                "T1078": "Valid Accounts"
            },
            "lateral_movement": {
                "T1021": "Remote Services",
                "T1080": "Taint Shared Content",
                "T1563": "Remote Service Session Hijacking"
            },
            "command_and_control": {
                "T1071": "Application Layer Protocol",
                "T1095": "Non-Application Layer Protocol",
                "T1105": "Ingress Tool Transfer"
            }
        }

    def map_tactics_to_techniques(self, tactics: List[str]) -> Dict[str, List[str]]:
        """Map tactics to specific techniques"""
        mapped = {}
        for tactic in tactics:
            if tactic in self.techniques_db:
                mapped[tactic] = list(self.techniques_db[tactic].keys())
        return mapped

    def generate_attack_matrix(self, scan_results: List[ScanResult]) -> Dict[str, Any]:
        """Generate ATT&CK matrix from scan results"""
        matrix = {
            "tactics_covered": set(),
            "techniques_identified": set(),
            "coverage_score": 0.0,
            "recommendations": []
        }

        for result in scan_results:
            if result.mitre_tactics:
                matrix["tactics_covered"].update(result.mitre_tactics)

                for tactic in result.mitre_tactics:
                    if tactic in self.techniques_db:
                        matrix["techniques_identified"].update(self.techniques_db[tactic].keys())

        # Calculate coverage score
        total_tactics = len(self.techniques_db)
        covered_tactics = len(matrix["tactics_covered"])
        matrix["coverage_score"] = (covered_tactics / total_tactics) * 100 if total_tactics > 0 else 0.0

        # Convert sets to lists for JSON serialization
        matrix["tactics_covered"] = list(matrix["tactics_covered"])
        matrix["techniques_identified"] = list(matrix["techniques_identified"])

        return matrix


class OWASPIntegration:
    """OWASP framework integration"""

    def __init__(self):
        self.logger = logging.getLogger("owasp")
        self.top_10 = self._load_owasp_top_10()

    def _load_owasp_top_10(self) -> Dict[str, str]:
        """Load OWASP Top 10 mappings"""
        return {
            "A01:2021": "Broken Access Control",
            "A02:2021": "Cryptographic Failures",
            "A03:2021": "Injection",
            "A04:2021": "Insecure Design",
            "A05:2021": "Security Misconfiguration",
            "A06:2021": "Vulnerable and Outdated Components",
            "A07:2021": "Identification and Authentication Failures",
            "A08:2021": "Software and Data Integrity Failures",
            "A09:2021": "Security Logging and Monitoring Failures",
            "A10:2021": "Server-Side Request Forgery"
        }

    def map_vulnerabilities(self, scan_results: List[ScanResult]) -> Dict[str, Any]:
        """Map scan results to OWASP Top 10"""
        mapping = {
            "owasp_categories": {},
            "compliance_score": 0.0,
            "recommendations": []
        }

        for result in scan_results:
            if result.tool_name in ["nikto", "sqlmap", "web_application"]:
                # Map web vulnerabilities to OWASP categories
                if "sql" in result.raw_output.lower() or "injection" in result.raw_output.lower():
                    mapping["owasp_categories"]["A03:2021"] = "Injection vulnerabilities found"

                if "xss" in result.raw_output.lower() or "script" in result.raw_output.lower():
                    mapping["owasp_categories"]["A01:2021"] = "Potential XSS vulnerabilities"

                if "auth" in result.raw_output.lower() or "login" in result.raw_output.lower():
                    mapping["owasp_categories"]["A07:2021"] = "Authentication issues detected"

        # Calculate compliance score
        identified_categories = len(mapping["owasp_categories"])
        total_categories = len(self.top_10)
        mapping["compliance_score"] = max(0, 100 - (identified_categories / total_categories * 100))

        return mapping


class WorkflowOrchestrator:
    """Multi-tool workflow orchestration"""

    def __init__(self, plugin_manager: PluginManager):
        self.plugin_manager = plugin_manager
        self.logger = logging.getLogger("workflow")
        self.workflows = self._define_workflows()

    def _define_workflows(self) -> Dict[str, Dict[str, Any]]:
        """Define standard penetration testing workflows"""
        return {
            "reconnaissance": {
                "description": "Information gathering and network discovery",
                "steps": [
                    {"plugin": "network_scanner", "action": "discover", "condition": None},
                    {"plugin": "network_scanner", "action": "scan", "condition": "hosts_found"},
                    {"plugin": "network_scanner", "action": "service_scan", "condition": "open_ports_found"}
                ]
            },
            "vulnerability_assessment": {
                "description": "Comprehensive vulnerability scanning",
                "steps": [
                    {"plugin": "network_scanner", "action": "comprehensive", "condition": None},
                    {"plugin": "web_application", "action": "comprehensive_scan", "condition": "web_services_found"},
                    {"plugin": "web_application", "action": "sql_injection", "condition": "web_forms_found"}
                ]
            },
            "credential_attack": {
                "description": "Password and credential attacks",
                "steps": [
                    {"plugin": "password_attack", "action": "hash_identify", "condition": "hashes_found"},
                    {"plugin": "password_attack", "action": "hashcat_crack", "condition": "hash_type_identified"},
                    {"plugin": "password_attack", "action": "john_crack", "condition": "shadow_file_found"}
                ]
            },
            "wireless_assessment": {
                "description": "Wireless network security testing",
                "steps": [
                    {"plugin": "wireless_attack", "action": "discover_networks", "condition": None},
                    {"plugin": "wireless_attack", "action": "capture_handshake", "condition": "wpa_networks_found"},
                    {"plugin": "wireless_attack", "action": "crack_wpa", "condition": "handshake_captured"}
                ]
            },
            "digital_forensics": {
                "description": "Digital forensics analysis workflow",
                "steps": [
                    {"plugin": "forensics", "action": "filesystem_analysis", "condition": None},
                    {"plugin": "forensics", "action": "memory_analysis", "condition": "memory_dump_available"},
                    {"plugin": "forensics", "action": "timeline_analysis", "condition": "filesystem_analyzed"}
                ]
            }
        }

    def execute_workflow(self, workflow_name: str, **kwargs) -> List[ScanResult]:
        """Execute a predefined workflow"""
        if workflow_name not in self.workflows:
            self.logger.error(f"Unknown workflow: {workflow_name}")
            return []

        workflow = self.workflows[workflow_name]
        results = []
        context = {}  # Shared context between steps

        self.logger.info(f"Starting workflow: {workflow_name}")

        for step in workflow["steps"]:
            plugin_name = step["plugin"]
            action = step["action"]
            condition = step["condition"]

            # Check condition
            if condition and not self._check_condition(condition, context, results):
                self.logger.info(f"Skipping step {plugin_name}:{action} - condition not met: {condition}")
                continue

            # Get plugin
            plugin = self.plugin_manager.get_plugin(plugin_name)
            if not plugin:
                self.logger.error(f"Plugin not found: {plugin_name}")
                continue

            # Execute step
            try:
                self.logger.info(f"Executing step: {plugin_name}:{action}")
                result = plugin.execute(action, **kwargs)
                results.append(result)

                # Update context
                self._update_context(context, result)

            except Exception as e:
                self.logger.error(f"Step failed {plugin_name}:{action}: {e}")
                continue

        self.logger.info(f"Workflow {workflow_name} completed with {len(results)} results")
        return results

    def _check_condition(self, condition: str, context: Dict[str, Any], results: List[ScanResult]) -> bool:
        """Check if workflow condition is met"""
        if condition == "hosts_found":
            return context.get("discovered_hosts", 0) > 0

        elif condition == "open_ports_found":
            return context.get("open_ports", 0) > 0

        elif condition == "web_services_found":
            return any("http" in str(result.parsed_data).lower() for result in results)

        elif condition == "web_forms_found":
            return any("form" in str(result.parsed_data).lower() for result in results)

        elif condition == "hashes_found":
            return context.get("hash_files_available", False)

        elif condition == "hash_type_identified":
            return context.get("hash_type", "") != ""

        elif condition == "shadow_file_found":
            return os.path.exists("/etc/shadow") or context.get("shadow_file", False)

        elif condition == "wpa_networks_found":
            return any("WPA" in str(result.parsed_data) for result in results)

        elif condition == "handshake_captured":
            return context.get("handshake_file", "") != ""

        elif condition == "memory_dump_available":
            return context.get("memory_dump", False)

        elif condition == "filesystem_analyzed":
            return context.get("filesystem_results", False)

        return True  # Default to true for unknown conditions

    def _update_context(self, context: Dict[str, Any], result: ScanResult):
        """Update workflow context based on scan result"""
        if result.tool_name == "network_scanner":
            if "hosts" in result.parsed_data:
                context["discovered_hosts"] = len(result.parsed_data["hosts"])

                # Count open ports
                open_ports = 0
                for host in result.parsed_data["hosts"]:
                    open_ports += len([p for p in host.get("ports", []) if p.get("state") == "open"])
                context["open_ports"] = open_ports

        elif result.tool_name == "wireless_attack":
            if result.parsed_data.get("handshake_captured"):
                context["handshake_file"] = result.parsed_data.get("cap_file", "")

        elif result.tool_name == "password_attack":
            if "possible_formats" in result.parsed_data:
                formats = result.parsed_data["possible_formats"]
                if formats:
                    context["hash_type"] = formats[0]  # Use first format

        elif result.tool_name == "forensics":
            if result.parsed_data.get("analysis_type") == "list_files":
                context["filesystem_results"] = True

    def list_workflows(self) -> Dict[str, str]:
        """List available workflows"""
        return {name: info["description"] for name, info in self.workflows.items()}


class ReportGenerator:
    """Unified reporting and export system"""

    def __init__(self):
        self.logger = logging.getLogger("report_generator")

    def generate_report(self, scan_results: List[ScanResult], 
                       format_type: str = "json",
                       include_mitre: bool = True,
                       include_owasp: bool = True) -> str:
        """Generate comprehensive security report"""

        if format_type.lower() == "json":
            return self._generate_json_report(scan_results, include_mitre, include_owasp)
        elif format_type.lower() == "csv":
            return self._generate_csv_report(scan_results)
        elif format_type.lower() == "pdf":
            return self._generate_pdf_report(scan_results, include_mitre, include_owasp)
        elif format_type.lower() == "html":
            return self._generate_html_report(scan_results, include_mitre, include_owasp)
        else:
            raise ValueError(f"Unsupported format: {format_type}")

    def _generate_json_report(self, results: List[ScanResult], 
                             include_mitre: bool, include_owasp: bool) -> str:
        """Generate JSON format report"""
        report = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_scans": len(results),
                "successful_scans": len([r for r in results if r.success]),
                "failed_scans": len([r for r in results if not r.success]),
                "average_risk_score": sum(r.risk_score for r in results) / len(results) if results else 0.0
            },
            "scan_results": [asdict(result) for result in results],
            "executive_summary": self._generate_executive_summary(results)
        }

        if include_mitre:
            mitre = MITREAttackIntegration()
            report["mitre_attack"] = mitre.generate_attack_matrix(results)

        if include_owasp:
            owasp = OWASPIntegration()
            report["owasp_analysis"] = owasp.map_vulnerabilities(results)

        return json.dumps(report, indent=2, default=str)

    def _generate_csv_report(self, results: List[ScanResult]) -> str:
        """Generate CSV format report"""
        output_file = f"/tmp/security_report_{int(time.time())}.csv"

        with open(output_file, 'w', newline='') as csvfile:
            fieldnames = ['timestamp', 'tool_name', 'target', 'success', 'risk_score', 'mitre_tactics', 'summary']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for result in results:
                writer.writerow({
                    'timestamp': result.timestamp,
                    'tool_name': result.tool_name,
                    'target': result.target,
                    'success': result.success,
                    'risk_score': result.risk_score,
                    'mitre_tactics': ",".join(result.mitre_tactics or []),
                    'summary': str(result.parsed_data)[:100] + "..." if len(str(result.parsed_data)) > 100 else str(result.parsed_data)
                })

        return output_file

    def _generate_pdf_report(self, results: List[ScanResult], 
                            include_mitre: bool, include_owasp: bool) -> str:
        """Generate PDF format report"""
        output_file = f"/tmp/security_report_{int(time.time())}.pdf"

        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter

            c = canvas.Canvas(output_file, pagesize=letter)
            width, height = letter

            # Title
            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, height - 50, "Security Assessment Report")

            # Metadata
            c.setFont("Helvetica", 12)
            y = height - 100
            c.drawString(50, y, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            y -= 20
            c.drawString(50, y, f"Total Scans: {len(results)}")
            y -= 20
            c.drawString(50, y, f"Successful: {len([r for r in results if r.success])}")
            y -= 40

            # Summary
            c.setFont("Helvetica-Bold", 14)
            c.drawString(50, y, "Executive Summary")
            y -= 20

            summary = self._generate_executive_summary(results)
            c.setFont("Helvetica", 10)
            for line in summary.split('\n')[:10]:  # First 10 lines
                c.drawString(50, y, line[:80])  # Truncate long lines
                y -= 15
                if y < 50:
                    c.showPage()
                    y = height - 50

            c.save()

        except ImportError:
            self.logger.error("ReportLab not available, cannot generate PDF")
            return ""

        return output_file

    def _generate_html_report(self, results: List[ScanResult], 
                             include_mitre: bool, include_owasp: bool) -> str:
        """Generate HTML format report"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Security Assessment Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .result {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
                .success {{ border-left: 5px solid #28a745; }}
                .failure {{ border-left: 5px solid #dc3545; }}
                .risk-high {{ color: #dc3545; font-weight: bold; }}
                .risk-medium {{ color: #ffc107; font-weight: bold; }}
                .risk-low {{ color: #28a745; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Security Assessment Report</h1>
                <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p>Total Scans: {len(results)} | Successful: {len([r for r in results if r.success])}</p>
            </div>

            <h2>Executive Summary</h2>
            <pre>{self._generate_executive_summary(results)}</pre>

            <h2>Detailed Results</h2>
        """

        for result in results:
            risk_class = "risk-low" if result.risk_score < 3 else ("risk-medium" if result.risk_score < 7 else "risk-high")
            success_class = "success" if result.success else "failure"

            html_content += f"""
            <div class="result {success_class}">
                <h3>{result.tool_name} - {result.target}</h3>
                <p><strong>Timestamp:</strong> {result.timestamp}</p>
                <p><strong>Success:</strong> {result.success}</p>
                <p><strong>Risk Score:</strong> <span class="{risk_class}">{result.risk_score}</span></p>
                <p><strong>MITRE Tactics:</strong> {', '.join(result.mitre_tactics or [])}</p>
                <details>
                    <summary>Raw Output</summary>
                    <pre>{result.raw_output[:1000]}...</pre>
                </details>
            </div>
            """

        html_content += "</body></html>"

        output_file = f"/tmp/security_report_{int(time.time())}.html"
        with open(output_file, 'w') as f:
            f.write(html_content)

        return output_file

    def _generate_executive_summary(self, results: List[ScanResult]) -> str:
        """Generate executive summary"""
        if not results:
            return "No scan results available."

        total_scans = len(results)
        successful_scans = len([r for r in results if r.success])
        high_risk_findings = len([r for r in results if r.risk_score >= 7])
        medium_risk_findings = len([r for r in results if 3 <= r.risk_score < 7])

        # Tool usage statistics
        tool_usage = {}
        for result in results:
            tool_usage[result.tool_name] = tool_usage.get(result.tool_name, 0) + 1

        # MITRE tactics coverage
        all_tactics = set()
        for result in results:
            if result.mitre_tactics:
                all_tactics.update(result.mitre_tactics)

        summary = f"""
SECURITY ASSESSMENT EXECUTIVE SUMMARY

Scan Statistics:
- Total Scans Performed: {total_scans}
- Successful Scans: {successful_scans} ({successful_scans/total_scans*100:.1f}%)
- Failed Scans: {total_scans - successful_scans} ({(total_scans-successful_scans)/total_scans*100:.1f}%)

Risk Assessment:
- High Risk Findings (7-10): {high_risk_findings}
- Medium Risk Findings (3-6): {medium_risk_findings}
- Low Risk Findings (0-2): {total_scans - high_risk_findings - medium_risk_findings}

Tools Utilized:
{chr(10).join([f"- {tool}: {count} scans" for tool, count in tool_usage.items()])}

MITRE ATT&CK Coverage:
- Tactics Covered: {len(all_tactics)}
- Tactics: {', '.join(sorted(all_tactics))}

Recommendations:
- Focus remediation efforts on {high_risk_findings} high-risk findings
- Review and validate {medium_risk_findings} medium-risk findings
- Consider implementing additional security controls for uncovered attack vectors
        """

        return summary.strip()
