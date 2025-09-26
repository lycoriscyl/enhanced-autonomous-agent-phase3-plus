# Phase 2 - Reverse Engineering Plugin
# Advanced binary analysis with radare2, Ghidra, and malware analysis

class ReverseEngineeringPlugin(AdvancedPluginInterface):
    """Advanced reverse engineering with radare2, Ghidra integration"""

    def get_info(self) -> PluginInfo:
        return PluginInfo(
            name="reverse_engineering",
            version="2.5", 
            description="Advanced reverse engineering with radare2, Ghidra, and binary analysis",
            author="Phase 2 Team",
            category="reverse_engineering",
            requires_root=False,
            dependencies=["radare2", "r2pipe", "ghidra", "strings", "file", "objdump"]
        )

    def get_advanced_capabilities(self) -> List[str]:
        return [
            "radare2_analysis",
            "ghidra_headless",
            "binary_analysis",
            "malware_analysis", 
            "function_analysis",
            "string_extraction",
            "disassembly_analysis"
        ]

    def execute(self, action: str, **kwargs) -> ScanResult:
        """Execute reverse engineering actions"""
        timestamp = datetime.now().isoformat()

        action_map = {
            "radare2_analysis": self._radare2_analysis,
            "ghidra_analysis": self._ghidra_headless_analysis,
            "binary_info": self._binary_information,
            "string_analysis": self._string_analysis,
            "function_analysis": self._function_analysis,
            "malware_scan": self._malware_analysis
        }

        if action in action_map:
            return action_map[action](kwargs, timestamp)
        else:
            return self._unknown_action_result(action, timestamp)

    def _radare2_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform radare2 analysis using r2pipe if available"""
        binary_file = kwargs.get('binary', '')
        analysis_depth = kwargs.get('depth', 'basic')  # basic, full, deep

        if not binary_file or not os.path.exists(binary_file):
            return self._error_result("radare2", binary_file, "Binary file not found", timestamp)

        try:
            if r2pipe is None:
                # Fallback to command line r2
                return self._radare2_cli_analysis(kwargs, timestamp)

            # Open binary with r2pipe
            r2 = r2pipe.open(binary_file, flags=['-2'])  # Disable stderr

            # Perform analysis based on depth
            if analysis_depth == 'basic':
                r2.cmd('aaa')  # Analyze all
            elif analysis_depth == 'full':
                r2.cmd('aaaa')  # More thorough analysis
            elif analysis_depth == 'deep':
                r2.cmd('aaaaa')  # Deep analysis

            # Get basic information
            file_info = r2.cmdj('ij')  # File info as JSON
            functions = r2.cmdj('aflj')  # Functions as JSON
            strings = r2.cmdj('izj')  # Strings as JSON
            imports = r2.cmdj('iij')  # Imports as JSON
            sections = r2.cmdj('iSj')  # Sections as JSON

            # Get entry point info
            entry_info = r2.cmdj('iej')  # Entry points as JSON

            # Calculate analysis metrics
            function_count = len(functions) if functions else 0
            string_count = len(strings) if strings else 0
            import_count = len(imports) if imports else 0

            parsed_data = {
                "file_info": file_info,
                "analysis_depth": analysis_depth,
                "function_count": function_count,
                "string_count": string_count,
                "import_count": import_count,
                "sections": sections[:5] if sections else [],  # First 5 sections
                "entry_points": entry_info,
                "functions": functions[:10] if functions else [],  # First 10 functions
                "strings": strings[:20] if strings else [],  # First 20 strings
                "imports": imports[:10] if imports else []  # First 10 imports
            }

            r2.quit()

            # Generate summary output
            arch = file_info.get('bin', {}).get('arch', 'Unknown') if file_info else 'Unknown'
            summary = f"""Radare2 Analysis Results:
File: {binary_file}
Architecture: {arch}
Functions: {function_count}
Strings: {string_count}
Imports: {import_count}
Analysis Depth: {analysis_depth}
"""

            return ScanResult(
                timestamp=timestamp,
                tool_name="radare2",
                target=binary_file,
                command=f"radare2 analysis ({analysis_depth})",
                success=True,
                raw_output=summary,
                parsed_data=parsed_data,
                mitre_tactics=["discovery", "collection"],
                risk_score=self._calculate_binary_risk_score(parsed_data)
            )

        except Exception as e:
            return self._error_result("radare2", binary_file, str(e), timestamp)

    def _radare2_cli_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Fallback radare2 analysis using CLI commands"""
        binary_file = kwargs.get('binary', '')

        # Create r2 script
        r2_script = f"""#!/bin/bash
r2 -q -A -c 'ij;afl;iz;ii;iS;ie;q' {binary_file}
"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.sh', delete=False) as f:
            f.write(r2_script)
            script_file = f.name

        try:
            os.chmod(script_file, 0o755)
            result = self._execute_command([script_file], timeout=120)

            # Basic parsing of output
            lines = result["stdout"].split('\n')
            functions = [line for line in lines if line.startswith('0x') and 'fcn.' in line]
            strings = [line for line in lines if 'str.' in line]

            parsed_data = {
                "analysis_method": "CLI fallback",
                "functions_found": len(functions),
                "strings_found": len(strings),
                "raw_lines": len(lines)
            }

            return ScanResult(
                timestamp=timestamp,
                tool_name="radare2_cli",
                target=binary_file,
                command=result["command"],
                success=result["success"],
                raw_output=result["stdout"][:1000] + "..." if len(result["stdout"]) > 1000 else result["stdout"],
                parsed_data=parsed_data,
                mitre_tactics=["discovery", "collection"],
                risk_score=len(functions) * 0.1
            )
        finally:
            if os.path.exists(script_file):
                os.unlink(script_file)

    def _ghidra_headless_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Perform Ghidra headless analysis"""
        binary_file = kwargs.get('binary', '')
        project_dir = kwargs.get('project_dir', '/tmp/ghidra_projects')
        project_name = kwargs.get('project_name', f'analysis_{int(time.time())}')

        if not binary_file or not os.path.exists(binary_file):
            return self._error_result("ghidra", binary_file, "Binary file not found", timestamp)

        # Check if analyzeHeadless is available
        headless_check = self._execute_command(["which", "analyzeHeadless"])
        if not headless_check["success"]:
            return self._error_result("ghidra", binary_file, "Ghidra analyzeHeadless not found in PATH", timestamp)

        # Ensure project directory exists
        os.makedirs(project_dir, exist_ok=True)

        # Ghidra headless analyzer command
        command = [
            "analyzeHeadless",
            project_dir,
            project_name,
            "-import", binary_file,
            "-noanalysis",  # Skip auto-analysis for speed
            "-scriptPath", "/opt/ghidra/Ghidra/Features/Base/ghidra_scripts",
            "-postScript", "ListFunctionsScript.java"  # Built-in script
        ]

        result = self._execute_command(command, timeout=300)

        # Parse Ghidra output for analysis results
        functions_found = self._parse_ghidra_functions(result["stdout"])

        parsed_data = {
            "project_location": f"{project_dir}/{project_name}",
            "binary_analyzed": binary_file,
            "functions_identified": len(functions_found),
            "analysis_complete": "ANALYZE" in result["stdout"] and result["success"],
            "functions": functions_found[:10],  # First 10 functions
            "ghidra_version": self._extract_ghidra_version(result["stdout"])
        }

        return ScanResult(
            timestamp=timestamp,
            tool_name="ghidra_headless",
            target=binary_file,
            command=result["command"],
            success=result["success"] and parsed_data["analysis_complete"],
            raw_output=result["stdout"][:1000] + "..." if len(result["stdout"]) > 1000 else result["stdout"],
            parsed_data=parsed_data,
            mitre_tactics=["discovery", "collection"],
            risk_score=self._calculate_binary_risk_score(parsed_data)
        )

    def _binary_information(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Extract basic binary information using standard tools"""
        binary_file = kwargs.get('binary', '')

        if not binary_file or not os.path.exists(binary_file):
            return self._error_result("file", binary_file, "Binary file not found", timestamp)

        # Get file type information
        file_cmd = self._execute_command(["file", binary_file])

        # Get strings
        strings_cmd = self._execute_command(["strings", "-n", "6", binary_file], timeout=60)

        # Get objdump info if it's an executable
        objdump_cmd = self._execute_command(["objdump", "-h", binary_file])

        # Get hexdump sample
        hexdump_cmd = self._execute_command(["hexdump", "-C", "-n", "256", binary_file])

        # Parse strings for interesting content
        strings_list = strings_cmd["stdout"].split('\n') if strings_cmd["success"] else []
        interesting_strings = [s for s in strings_list if len(s) > 4 and any(keyword in s.lower() for keyword in 
                              ['password', 'key', 'secret', 'token', 'api', 'url', 'http', 'admin', 'config'])]

        # Analyze file header
        file_header = hexdump_cmd["stdout"].split('\n')[0] if hexdump_cmd["success"] else ""

        parsed_data = {
            "file_type": file_cmd["stdout"].strip() if file_cmd["success"] else "Unknown",
            "file_size": os.path.getsize(binary_file),
            "file_header": file_header,
            "total_strings": len(strings_list),
            "interesting_strings": interesting_strings[:15],  # First 15 interesting strings
            "has_sections": objdump_cmd["success"],
            "is_executable": "executable" in file_cmd.get("stdout", "").lower(),
            "is_elf": "ELF" in file_cmd.get("stdout", ""),
            "is_pe": "PE32" in file_cmd.get("stdout", "")
        }

        # Calculate suspicion score
        suspicion_indicators = len(interesting_strings)
        if parsed_data["is_executable"]:
            suspicion_indicators += 1

        return ScanResult(
            timestamp=timestamp,
            tool_name="binary_analysis",
            target=binary_file,
            command="file + strings + objdump + hexdump analysis",
            success=True,
            raw_output=f"File type: {parsed_data['file_type'][:100]}\nInteresting strings: {len(interesting_strings)}",
            parsed_data=parsed_data,
            mitre_tactics=["collection", "discovery"],
            risk_score=min(len(interesting_strings) * 0.3 + suspicion_indicators, 10.0)
        )

    def _string_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Advanced string analysis with categorization"""
        binary_file = kwargs.get('binary', '')
        min_length = kwargs.get('min_length', 4)
        encoding = kwargs.get('encoding', 'ascii')

        if not binary_file or not os.path.exists(binary_file):
            return self._error_result("strings", binary_file, "Binary file not found", timestamp)

        # Build strings command
        command = ["strings"]

        if min_length > 4:
            command.extend(["-n", str(min_length)])

        if encoding == 'unicode':
            command.extend(["-e", "l"])  # Little-endian 16-bit
        elif encoding == 'big-endian':
            command.extend(["-e", "b"])  # Big-endian 16-bit

        command.append(binary_file)

        result = self._execute_command(command, timeout=120)

        if result["success"]:
            strings_list = result["stdout"].split('\n')

            # Categorize strings
            categories = {
                'urls': [s for s in strings_list if any(proto in s.lower() for proto in ['http://', 'https://', 'ftp://'])],
                'emails': [s for s in strings_list if '@' in s and '.' in s and len(s) > 5],
                'ip_addresses': [s for s in strings_list if self._is_ip_address(s)],
                'file_paths': [s for s in strings_list if ('\\' in s or ('/' in s and len(s) > 6))],
                'registry_keys': [s for s in strings_list if 'HKEY_' in s or '\\SOFTWARE\\' in s],
                'api_calls': [s for s in strings_list if any(api in s for api in 
                             ['CreateFile', 'WriteFile', 'RegOpenKey', 'GetProcAddress', 'LoadLibrary'])],
                'crypto_strings': [s for s in strings_list if any(crypto in s.lower() for crypto in 
                                  ['encrypt', 'decrypt', 'cipher', 'hash', 'aes', 'rsa', 'md5', 'sha'])],
                'secrets': [s for s in strings_list if any(secret in s.lower() for secret in 
                           ['password', 'passwd', 'key', 'secret', 'token', 'api_key', 'auth'])]
            }

            # Remove empty strings and limit results
            for category in categories:
                categories[category] = [s for s in categories[category] if s.strip()][:10]

            # Calculate risk score
            risk_factors = {
                'urls': len(categories['urls']) * 0.2,
                'emails': len(categories['emails']) * 0.2,
                'ip_addresses': len(categories['ip_addresses']) * 0.5,
                'secrets': len(categories['secrets']) * 1.0,
                'crypto_strings': len(categories['crypto_strings']) * 0.3,
                'api_calls': len(categories['api_calls']) * 0.1
            }

            total_risk = sum(risk_factors.values())

            parsed_data = {
                "total_strings": len(strings_list),
                "encoding_used": encoding,
                "min_length": min_length,
                "categories": categories,
                "category_counts": {k: len(v) for k, v in categories.items()},
                "risk_factors": risk_factors,
                "high_risk_indicators": sum(1 for v in risk_factors.values() if v > 1.0)
            }

            return ScanResult(
                timestamp=timestamp,
                tool_name="strings",
                target=binary_file,
                command=result["command"],
                success=True,
                raw_output=f"Analyzed {len(strings_list)} strings across {len(categories)} categories",
                parsed_data=parsed_data,
                mitre_tactics=["collection", "credential_access"],
                risk_score=min(total_risk, 10.0)
            )

        return self._error_result("strings", binary_file, result.get("stderr", "Analysis failed"), timestamp)

    def _function_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Basic function analysis using objdump and nm"""
        binary_file = kwargs.get('binary', '')

        if not binary_file or not os.path.exists(binary_file):
            return self._error_result("objdump", binary_file, "Binary file not found", timestamp)

        # Get function symbols using nm
        nm_result = self._execute_command(["nm", "-D", binary_file], timeout=30)

        # Get disassembly headers using objdump  
        objdump_result = self._execute_command(["objdump", "-t", binary_file], timeout=30)

        # Parse function information
        functions = []
        if nm_result["success"]:
            nm_lines = nm_result["stdout"].split('\n')
            for line in nm_lines:
                if ' T ' in line or ' t ' in line:  # Text (code) symbols
                    parts = line.strip().split()
                    if len(parts) >= 3:
                        functions.append({
                            'address': parts[0] if parts[0] != '' else '00000000',
                            'type': parts[1],
                            'name': parts[2] if len(parts) > 2 else 'unknown'
                        })

        # Analyze function names for suspicious patterns
        suspicious_functions = []
        dangerous_patterns = ['exec', 'system', 'shell', 'cmd', 'eval', 'strcpy', 'gets', 'sprintf']

        for func in functions:
            func_name = func.get('name', '').lower()
            if any(pattern in func_name for pattern in dangerous_patterns):
                suspicious_functions.append(func)

        parsed_data = {
            "total_functions": len(functions),
            "suspicious_functions": len(suspicious_functions),
            "function_list": functions[:20],  # First 20 functions
            "suspicious_list": suspicious_functions[:10],  # First 10 suspicious
            "analysis_tools": ["nm", "objdump"],
            "has_dynamic_symbols": nm_result["success"]
        }

        return ScanResult(
            timestamp=timestamp,
            tool_name="function_analysis",
            target=binary_file,
            command="nm + objdump function analysis",
            success=nm_result["success"] or objdump_result["success"],
            raw_output=f"Found {len(functions)} functions, {len(suspicious_functions)} suspicious",
            parsed_data=parsed_data,
            mitre_tactics=["discovery"],
            risk_score=len(suspicious_functions) * 0.5 + (len(functions) * 0.01)
        )

    def _malware_analysis(self, kwargs: Dict[str, Any], timestamp: str) -> ScanResult:
        """Comprehensive malware analysis indicators"""
        binary_file = kwargs.get('binary', '')

        if not binary_file or not os.path.exists(binary_file):
            return self._error_result("malware_analysis", binary_file, "Binary file not found", timestamp)

        # Multiple analysis vectors
        indicators = {
            "packing_indicators": 0,
            "network_indicators": 0,
            "crypto_indicators": 0,
            "persistence_indicators": 0,
            "evasion_indicators": 0,
            "injection_indicators": 0
        }

        detailed_findings = {category: [] for category in indicators.keys()}

        # Get strings for pattern analysis
        strings_result = self._execute_command(["strings", "-n", "5", binary_file])
        if strings_result["success"]:
            strings_list = strings_result["stdout"].split('\n')

            # Pattern categories for malware detection
            patterns = {
                "packing_indicators": ['upx', 'pack', 'compress', 'obfuscat', 'encrypt'],
                "network_indicators": ['http', 'tcp', 'udp', 'dns', 'socket', 'connect', 'download', 'POST', 'GET'],
                "crypto_indicators": ['encrypt', 'decrypt', 'cipher', 'hash', 'crypto', 'aes', 'rsa', 'md5', 'sha', 'base64'],
                "persistence_indicators": ['registry', 'startup', 'service', 'schedule', 'autorun', 'boot', 'HKEY'],
                "evasion_indicators": ['vm', 'virtual', 'sandbox', 'debug', 'trace', 'monitor', 'detect', 'sleep'],
                "injection_indicators": ['inject', 'hook', 'dll', 'process', 'memory', 'writeprocess', 'createremote']
            }

            for string in strings_list:
                string_lower = string.lower()
                for category, pattern_list in patterns.items():
                    for pattern in pattern_list:
                        if pattern in string_lower and len(string.strip()) > 3:
                            indicators[category] += 1
                            detailed_findings[category].append(string.strip()[:50])  # First 50 chars
                            break  # Only count once per string per category

        # File entropy analysis (simplified)
        try:
            with open(binary_file, 'rb') as f:
                data = f.read(1024)  # First 1KB
                entropy = self._calculate_entropy(data)
        except:
            entropy = 0.0

        # High entropy might indicate packing/encryption
        if entropy > 7.0:
            indicators["packing_indicators"] += 2
            detailed_findings["packing_indicators"].append(f"High entropy: {entropy:.2f}")

        # Calculate overall threat score
        weights = {
            "packing_indicators": 0.3,
            "network_indicators": 0.4, 
            "crypto_indicators": 0.2,
            "persistence_indicators": 0.6,
            "evasion_indicators": 0.5,
            "injection_indicators": 0.8
        }

        threat_score = sum(indicators[cat] * weights[cat] for cat in indicators.keys())
        threat_score = min(threat_score, 10.0)

        # Determine threat level
        if threat_score >= 8.0:
            threat_level = "CRITICAL"
        elif threat_score >= 6.0:
            threat_level = "HIGH"
        elif threat_score >= 3.0:
            threat_level = "MEDIUM"
        elif threat_score >= 1.0:
            threat_level = "LOW"
        else:
            threat_level = "CLEAN"

        # Limit detailed findings
        for category in detailed_findings:
            detailed_findings[category] = detailed_findings[category][:5]

        parsed_data = {
            "indicators": indicators,
            "detailed_findings": detailed_findings,
            "total_indicators": sum(indicators.values()),
            "threat_score": round(threat_score, 2),
            "threat_level": threat_level,
            "file_size": os.path.getsize(binary_file),
            "entropy": round(entropy, 2),
            "analysis_categories": [k for k, v in indicators.items() if v > 0]
        }

        return ScanResult(
            timestamp=timestamp,
            tool_name="malware_analysis",
            target=binary_file,
            command="comprehensive malware indicators analysis",
            success=True,
            raw_output=f"Threat Level: {threat_level}, Score: {threat_score:.2f}, Indicators: {sum(indicators.values())}",
            parsed_data=parsed_data,
            mitre_tactics=["defense_evasion", "collection", "persistence"],
            risk_score=threat_score
        )

    # Helper methods

    def _parse_ghidra_functions(self, output: str) -> List[str]:
        """Parse function names from Ghidra output"""
        functions = []
        lines = output.split('\n')
        for line in lines:
            # Look for function patterns in Ghidra output
            if 'function' in line.lower() or 'FUN_' in line or 'sub_' in line:
                # Extract function names (simplified parsing)
                words = line.split()
                for word in words:
                    if (word.startswith('FUN_') or word.startswith('sub_') or 
                        word.startswith('main') or word.startswith('_')):
                        functions.append(word)
                        break
        return list(set(functions))  # Remove duplicates

    def _extract_ghidra_version(self, output: str) -> str:
        """Extract Ghidra version from output"""
        lines = output.split('\n')
        for line in lines:
            if 'Ghidra' in line and 'Version' in line:
                return line.strip()
        return "Unknown version"

    def _is_ip_address(self, string: str) -> bool:
        """Check if string is a valid IP address"""
        try:
            parts = string.split('.')
            if len(parts) != 4:
                return False
            for part in parts:
                if not part.isdigit() or int(part) > 255:
                    return False
            return True
        except:
            return False

    def _calculate_entropy(self, data: bytes) -> float:
        """Calculate Shannon entropy of data"""
        if not data:
            return 0.0

        import math
        entropy = 0.0

        # Count byte frequencies
        frequencies = {}
        for byte in data:
            frequencies[byte] = frequencies.get(byte, 0) + 1

        # Calculate entropy
        data_len = len(data)
        for count in frequencies.values():
            if count > 0:
                frequency = count / data_len
                entropy -= frequency * math.log2(frequency)

        return entropy

    def _calculate_binary_risk_score(self, parsed_data: Dict[str, Any]) -> float:
        """Calculate risk score for binary analysis"""
        risk_score = 0.0

        # Factor in number of functions
        functions = (parsed_data.get('function_count', 0) or 
                    parsed_data.get('functions_identified', 0) or
                    parsed_data.get('total_functions', 0))
        risk_score += min(functions * 0.02, 2.0)

        # Factor in suspicious strings/findings
        suspicious_items = (parsed_data.get('interesting_strings', []) or
                           parsed_data.get('suspicious_functions', []) or
                           parsed_data.get('detailed_findings', {}))

        if isinstance(suspicious_items, list):
            risk_score += len(suspicious_items) * 0.3
        elif isinstance(suspicious_items, dict):
            risk_score += sum(len(v) for v in suspicious_items.values()) * 0.2

        # Factor in imports/calls
        imports = parsed_data.get('import_count', 0)
        risk_score += min(imports * 0.05, 1.5)

        return min(risk_score, 10.0)
