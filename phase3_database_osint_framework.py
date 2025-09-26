#!/usr/bin/env python3
"""
Enhanced Autonomous Agent Phase 3+ - Database Security & OSINT Framework
Advanced database security testing and OSINT intelligence gathering

Features:
- Comprehensive database security assessment
- Multi-database support (MySQL, PostgreSQL, Oracle, MongoDB, etc.)
- Advanced injection testing (SQL, NoSQL, ORM)
- Database configuration auditing
- OSINT intelligence automation
- Social media intelligence gathering
- Domain and infrastructure analysis
"""

import asyncio
import subprocess
import json
import time
import logging
import sqlite3
import requests
import threading
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import socket
import dns.resolver
import whois
from urllib.parse import urlparse

@dataclass
class DatabaseTarget:
    """Database target configuration"""
    host: str
    port: int
    database_type: str  # mysql, postgresql, oracle, mongodb, etc.
    database_name: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    connection_string: Optional[str] = None
    ssl_enabled: bool = False
    authentication: Dict[str, str] = field(default_factory=dict)

@dataclass
class OSINTTarget:
    """OSINT investigation target"""
    target_type: str  # domain, ip, person, organization, email
    target_value: str
    investigation_depth: str = "standard"  # surface, standard, deep
    data_sources: List[str] = field(default_factory=list)
    
@dataclass
class DatabaseAssessmentResult:
    """Database security assessment result"""
    target: DatabaseTarget
    assessment_id: str
    start_time: datetime
    end_time: datetime
    vulnerabilities: List[Dict[str, Any]]
    configuration_issues: List[Dict[str, Any]]
    injection_results: List[Dict[str, Any]]
    privilege_analysis: Dict[str, Any]
    compliance_status: Dict[str, Any]
    recommendations: List[str]
    risk_score: float
    tools_used: List[str]

@dataclass
class OSINTResult:
    """OSINT intelligence gathering result"""
    target: OSINTTarget
    investigation_id: str
    start_time: datetime
    end_time: datetime
    domain_intelligence: Dict[str, Any]
    infrastructure_data: Dict[str, Any]
    social_intelligence: Dict[str, Any]
    threat_indicators: List[Dict[str, Any]]
    related_entities: List[Dict[str, Any]]
    confidence_score: float
    sources_used: List[str]


class AdvancedDatabaseSecurityPlugin:
    """Advanced database security testing and assessment"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("database_security")
        
        # Database connection handlers
        self.db_handlers = {
            'mysql': self._handle_mysql,
            'postgresql': self._handle_postgresql,
            'oracle': self._handle_oracle,
            'mssql': self._handle_mssql,
            'mongodb': self._handle_mongodb,
            'redis': self._handle_redis,
            'cassandra': self._handle_cassandra,
            'elasticsearch': self._handle_elasticsearch
        }
        
        # Injection testing modules
        self.injection_modules = {
            'sql_injection': self._test_sql_injection,
            'nosql_injection': self._test_nosql_injection,
            'orm_injection': self._test_orm_injection,
            'ldap_injection': self._test_ldap_injection,
            'xml_injection': self._test_xml_injection
        }
        
        # Configuration audit rules
        self.audit_rules = self._load_audit_rules()
        
        self.logger.info("Advanced Database Security Plugin initialized")
    
    def comprehensive_database_assessment(self, target: DatabaseTarget) -> DatabaseAssessmentResult:
        """Perform comprehensive database security assessment"""
        
        assessment_id = f"db_assessment_{int(time.time())}"
        start_time = datetime.now()
        
        self.logger.info(f"Starting database assessment: {assessment_id}")
        self.logger.info(f"Target: {target.database_type}://{target.host}:{target.port}")
        
        vulnerabilities = []
        configuration_issues = []
        injection_results = []
        tools_used = []
        
        try:
            # Phase 1: Database Discovery and Fingerprinting
            discovery_results = self._database_discovery(target)
            vulnerabilities.extend(discovery_results.get('vulnerabilities', []))
            tools_used.extend(['nmap', 'database_scanner'])
            
            # Phase 2: Authentication and Authorization Testing
            auth_results = self._test_authentication(target)
            vulnerabilities.extend(auth_results.get('vulnerabilities', []))
            tools_used.extend(['custom_auth_tester'])
            
            # Phase 3: Injection Testing
            for injection_type, test_function in self.injection_modules.items():
                results = test_function(target)
                injection_results.extend(results)
                tools_used.append(f"{injection_type}_tester")
            
            # Phase 4: Configuration Auditing
            config_results = self._audit_configuration(target)
            configuration_issues.extend(config_results)
            tools_used.append('config_auditor')
            
            # Phase 5: Privilege Analysis
            privilege_analysis = self._analyze_privileges(target)
            tools_used.append('privilege_analyzer')
            
            # Phase 6: Compliance Assessment
            compliance_status = self._assess_compliance(target, vulnerabilities, configuration_issues)
            
            # Phase 7: Risk Scoring
            risk_score = self._calculate_risk_score(vulnerabilities, configuration_issues, injection_results)
            
            # Phase 8: Generate Recommendations
            recommendations = self._generate_recommendations(vulnerabilities, configuration_issues)
            
        except Exception as e:
            self.logger.error(f"Database assessment error: {e}")
            vulnerabilities.append({
                'type': 'assessment_error',
                'severity': 'medium',
                'description': f"Assessment error: {str(e)}",
                'recommendation': 'Review target configuration and retry assessment'
            })
            privilege_analysis = {}
            compliance_status = {}
            risk_score = 0.0
            recommendations = []
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        assessment_result = DatabaseAssessmentResult(
            target=target,
            assessment_id=assessment_id,
            start_time=start_time,
            end_time=end_time,
            vulnerabilities=vulnerabilities,
            configuration_issues=configuration_issues,
            injection_results=injection_results,
            privilege_analysis=privilege_analysis,
            compliance_status=compliance_status,
            recommendations=recommendations,
            risk_score=risk_score,
            tools_used=list(set(tools_used))  # Remove duplicates
        )
        
        self.logger.info(f"Database assessment completed: {len(vulnerabilities)} vulnerabilities found")
        self.logger.info(f"Assessment duration: {duration:.2f} seconds")
        
        return assessment_result
    
    def _database_discovery(self, target: DatabaseTarget) -> Dict[str, Any]:
        """Discover and fingerprint database services"""
        
        results = {'vulnerabilities': [], 'services': [], 'versions': []}
        
        try:
            # Port scanning for database services
            common_db_ports = {
                3306: 'mysql',
                5432: 'postgresql', 
                1521: 'oracle',
                1433: 'mssql',
                27017: 'mongodb',
                6379: 'redis',
                9042: 'cassandra',
                9200: 'elasticsearch'
            }
            
            for port, db_type in common_db_ports.items():
                if self._is_port_open(target.host, port):
                    results['services'].append({
                        'port': port,
                        'service': db_type,
                        'status': 'open'
                    })
                    
                    # Version detection
                    version = self._detect_database_version(target.host, port, db_type)
                    if version:
                        results['versions'].append({
                            'service': db_type,
                            'version': version,
                            'port': port
                        })
                        
                        # Check for known vulnerabilities in this version
                        version_vulns = self._check_version_vulnerabilities(db_type, version)
                        results['vulnerabilities'].extend(version_vulns)
            
            # Service-specific discovery
            if target.database_type in self.db_handlers:
                handler_results = self.db_handlers[target.database_type](target, 'discovery')
                results['vulnerabilities'].extend(handler_results.get('vulnerabilities', []))
            
        except Exception as e:
            self.logger.error(f"Database discovery error: {e}")
        
        return results
    
    def _test_sql_injection(self, target: DatabaseTarget) -> List[Dict[str, Any]]:
        """Test for SQL injection vulnerabilities"""
        
        injection_results = []
        
        try:
            # Common SQL injection payloads
            sql_payloads = [
                "' OR '1'='1",
                "' OR '1'='1' --",
                "' OR '1'='1' /*",
                "'; DROP TABLE users; --",
                "' UNION SELECT 1,2,3 --",
                "admin'--",
                "admin' /*",
                "' OR 1=1#",
                "' OR 1=1 --",
                "1' ORDER BY 1--+",
                "1' ORDER BY 2--+",
                "1' ORDER BY 3--+"
            ]
            
            # Test different injection points
            injection_points = [
                'login_form',
                'search_parameter',
                'id_parameter',
                'order_by_clause',
                'where_clause'
            ]
            
            for point in injection_points:
                for payload in sql_payloads:
                    result = self._test_injection_payload(target, point, payload, 'sql')
                    if result and result.get('vulnerable'):
                        injection_results.append({
                            'type': 'sql_injection',
                            'injection_point': point,
                            'payload': payload,
                            'severity': self._classify_injection_severity(result),
                            'evidence': result.get('evidence', ''),
                            'description': f"SQL injection vulnerability found at {point}",
                            'recommendation': 'Use parameterized queries and input validation'
                        })
                        break  # Found vulnerability, move to next point
            
        except Exception as e:
            self.logger.error(f"SQL injection testing error: {e}")
        
        return injection_results
    
    def _test_nosql_injection(self, target: DatabaseTarget) -> List[Dict[str, Any]]:
        """Test for NoSQL injection vulnerabilities"""
        
        injection_results = []
        
        try:
            # NoSQL injection payloads for different databases
            nosql_payloads = {
                'mongodb': [
                    "'; return true; var dummy='",
                    "' || '1'=='1",
                    "'; return(true); var dum='x",
                    "$where: '1 == 1'",
                    "'; return db.getCollectionNames(); var a='"
                ],
                'couchdb': [
                    "'; emit('all', null); var a='",
                    "'; return true; var a='",
                    "'; startkey=null; var a='"
                ],
                'redis': [
                    "*",
                    "*/*",
                    "config get *"
                ]
            }
            
            db_type = target.database_type.lower()
            if db_type in nosql_payloads:
                payloads = nosql_payloads[db_type]
                
                for payload in payloads:
                    result = self._test_injection_payload(target, 'query_parameter', payload, 'nosql')
                    if result and result.get('vulnerable'):
                        injection_results.append({
                            'type': 'nosql_injection',
                            'database_type': db_type,
                            'payload': payload,
                            'severity': self._classify_injection_severity(result),
                            'evidence': result.get('evidence', ''),
                            'description': f"NoSQL injection vulnerability in {db_type}",
                            'recommendation': 'Sanitize input and use database-specific security measures'
                        })
            
        except Exception as e:
            self.logger.error(f"NoSQL injection testing error: {e}")
        
        return injection_results
    
    def _audit_configuration(self, target: DatabaseTarget) -> List[Dict[str, Any]]:
        """Audit database configuration for security issues"""
        
        configuration_issues = []
        
        try:
            # Database-specific configuration checks
            db_type = target.database_type.lower()
            
            if db_type == 'mysql':
                issues = self._audit_mysql_config(target)
            elif db_type == 'postgresql':
                issues = self._audit_postgresql_config(target)
            elif db_type == 'mongodb':
                issues = self._audit_mongodb_config(target)
            elif db_type == 'redis':
                issues = self._audit_redis_config(target)
            else:
                issues = self._audit_generic_config(target)
            
            configuration_issues.extend(issues)
            
        except Exception as e:
            self.logger.error(f"Configuration audit error: {e}")
            configuration_issues.append({
                'type': 'audit_error',
                'severity': 'low',
                'description': f"Configuration audit failed: {str(e)}",
                'recommendation': 'Manual configuration review recommended'
            })
        
        return configuration_issues
    
    def _calculate_risk_score(self, vulnerabilities: List[Dict[str, Any]], 
                            config_issues: List[Dict[str, Any]], 
                            injection_results: List[Dict[str, Any]]) -> float:
        """Calculate overall risk score for database assessment"""
        
        # Severity scoring
        severity_scores = {
            'critical': 10.0,
            'high': 7.5,
            'medium': 5.0,
            'low': 2.5,
            'info': 1.0
        }
        
        total_score = 0.0
        total_weight = 0.0
        
        # Score vulnerabilities (weight: 1.0)
        for vuln in vulnerabilities:
            severity = vuln.get('severity', 'medium').lower()
            score = severity_scores.get(severity, 5.0)
            total_score += score
            total_weight += 1.0
        
        # Score configuration issues (weight: 0.7)
        for issue in config_issues:
            severity = issue.get('severity', 'low').lower()
            score = severity_scores.get(severity, 2.5) * 0.7
            total_score += score
            total_weight += 0.7
        
        # Score injection results (weight: 1.2 - more critical)
        for injection in injection_results:
            severity = injection.get('severity', 'high').lower()
            score = severity_scores.get(severity, 7.5) * 1.2
            total_score += score
            total_weight += 1.2
        
        # Calculate weighted average (0-10 scale)
        if total_weight > 0:
            risk_score = total_score / total_weight
        else:
            risk_score = 0.0
        
        return min(risk_score, 10.0)


class AdvancedOSINTAutomationFramework:
    """Advanced OSINT intelligence gathering and automation"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("osint_framework")
        
        # OSINT data sources
        self.osint_sources = {
            'domain_intelligence': {
                'whois': self._whois_lookup,
                'dns_records': self._dns_enumeration,
                'subdomain_discovery': self._subdomain_discovery,
                'certificate_transparency': self._certificate_transparency,
                'domain_reputation': self._domain_reputation
            },
            'infrastructure_analysis': {
                'port_scanning': self._infrastructure_scanning,
                'service_detection': self._service_detection,
                'technology_stack': self._technology_detection,
                'cdn_analysis': self._cdn_analysis,
                'geolocation': self._geolocation_analysis
            },
            'social_intelligence': {
                'social_media': self._social_media_intelligence,
                'employee_discovery': self._employee_discovery,
                'breach_data': self._breach_data_analysis,
                'email_harvesting': self._email_harvesting,
                'document_metadata': self._document_metadata_extraction
            },
            'threat_intelligence': {
                'malware_analysis': self._malware_analysis,
                'ioc_correlation': self._ioc_correlation,
                'threat_feeds': self._threat_feeds_analysis,
                'dark_web_monitoring': self._dark_web_monitoring
            }
        }
        
        # API keys for external services
        self.api_keys = {
            'shodan': config.get('shodan_api_key', ''),
            'virustotal': config.get('virustotal_api_key', ''),
            'censys': config.get('censys_api_key', ''),
            'builtwith': config.get('builtwith_api_key', ''),
            'hunter': config.get('hunter_api_key', ''),
            'pipl': config.get('pipl_api_key', '')
        }
        
        self.logger.info("Advanced OSINT Automation Framework initialized")
    
    def comprehensive_osint_assessment(self, targets: List[OSINTTarget]) -> OSINTResult:
        """Perform comprehensive OSINT intelligence gathering"""
        
        investigation_id = f"osint_{int(time.time())}"
        start_time = datetime.now()
        
        self.logger.info(f"Starting OSINT investigation: {investigation_id}")
        self.logger.info(f"Targets: {len(targets)} entities")
        
        all_domain_intelligence = {}
        all_infrastructure_data = {}
        all_social_intelligence = {}
        all_threat_indicators = []
        all_related_entities = []
        sources_used = []
        
        for target in targets:
            self.logger.info(f"Investigating: {target.target_type} - {target.target_value}")
            
            try:
                # Domain Intelligence Gathering
                if target.target_type in ['domain', 'url', 'ip']:
                    domain_intel = self._gather_domain_intelligence(target)
                    all_domain_intelligence[target.target_value] = domain_intel
                    sources_used.extend(domain_intel.get('sources', []))
                
                # Infrastructure Analysis
                if target.target_type in ['domain', 'ip', 'organization']:
                    infra_data = self._gather_infrastructure_data(target)
                    all_infrastructure_data[target.target_value] = infra_data
                    sources_used.extend(infra_data.get('sources', []))
                
                # Social Intelligence
                if target.target_type in ['person', 'organization', 'email', 'domain']:
                    social_intel = self._gather_social_intelligence(target)
                    all_social_intelligence[target.target_value] = social_intel
                    sources_used.extend(social_intel.get('sources', []))
                
                # Threat Indicators
                threat_indicators = self._gather_threat_intelligence(target)
                all_threat_indicators.extend(threat_indicators)
                
                # Related Entity Discovery
                related = self._discover_related_entities(target)
                all_related_entities.extend(related)
                
            except Exception as e:
                self.logger.error(f"OSINT investigation error for {target.target_value}: {e}")
        
        # Calculate confidence score
        confidence_score = self._calculate_osint_confidence(
            all_domain_intelligence, 
            all_infrastructure_data, 
            all_social_intelligence,
            sources_used
        )
        
        end_time = datetime.now()
        
        # Create composite result for all targets
        primary_target = targets[0] if targets else OSINTTarget("unknown", "unknown")
        
        osint_result = OSINTResult(
            target=primary_target,
            investigation_id=investigation_id,
            start_time=start_time,
            end_time=end_time,
            domain_intelligence=all_domain_intelligence,
            infrastructure_data=all_infrastructure_data,
            social_intelligence=all_social_intelligence,
            threat_indicators=all_threat_indicators,
            related_entities=all_related_entities,
            confidence_score=confidence_score,
            sources_used=list(set(sources_used))
        )
        
        duration = (end_time - start_time).total_seconds()
        self.logger.info(f"OSINT investigation completed in {duration:.2f} seconds")
        self.logger.info(f"Confidence score: {confidence_score:.2f}")
        
        return osint_result
    
    def _gather_domain_intelligence(self, target: OSINTTarget) -> Dict[str, Any]:
        """Gather comprehensive domain intelligence"""
        
        domain_intelligence = {
            'whois_data': {},
            'dns_records': {},
            'subdomains': [],
            'certificates': [],
            'reputation': {},
            'sources': []
        }
        
        try:
            domain = target.target_value
            if target.target_type == 'url':
                domain = urlparse(target.target_value).netloc
            
            # WHOIS lookup
            try:
                whois_data = whois.whois(domain)
                domain_intelligence['whois_data'] = {
                    'registrar': str(whois_data.get('registrar', '')),
                    'creation_date': str(whois_data.get('creation_date', '')),
                    'expiration_date': str(whois_data.get('expiration_date', '')),
                    'name_servers': whois_data.get('name_servers', []),
                    'emails': whois_data.get('emails', [])
                }
                domain_intelligence['sources'].append('whois')
            except Exception as e:
                self.logger.warning(f"WHOIS lookup failed for {domain}: {e}")
            
            # DNS enumeration
            dns_records = self._dns_enumeration(domain)
            domain_intelligence['dns_records'] = dns_records
            if dns_records:
                domain_intelligence['sources'].append('dns')
            
            # Subdomain discovery
            subdomains = self._subdomain_discovery(domain)
            domain_intelligence['subdomains'] = subdomains
            if subdomains:
                domain_intelligence['sources'].append('subdomain_enum')
            
            # Certificate transparency
            certificates = self._certificate_transparency(domain)
            domain_intelligence['certificates'] = certificates
            if certificates:
                domain_intelligence['sources'].append('certificate_transparency')
            
            # Domain reputation
            reputation = self._domain_reputation(domain)
            domain_intelligence['reputation'] = reputation
            if reputation:
                domain_intelligence['sources'].append('reputation_services')
        
        except Exception as e:
            self.logger.error(f"Domain intelligence gathering error: {e}")
        
        return domain_intelligence
    
    def _dns_enumeration(self, domain: str) -> Dict[str, Any]:
        """Comprehensive DNS record enumeration"""
        
        dns_data = {}
        record_types = ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA', 'PTR']
        
        try:
            resolver = dns.resolver.Resolver()
            
            for record_type in record_types:
                try:
                    answers = resolver.resolve(domain, record_type)
                    dns_data[record_type] = [str(answer) for answer in answers]
                except dns.resolver.NXDOMAIN:
                    continue
                except dns.resolver.NoAnswer:
                    continue
                except Exception as e:
                    self.logger.debug(f"DNS lookup error for {domain} {record_type}: {e}")
                    continue
        
        except Exception as e:
            self.logger.error(f"DNS enumeration error for {domain}: {e}")
        
        return dns_data
    
    def _subdomain_discovery(self, domain: str) -> List[str]:
        """Discover subdomains using multiple techniques"""
        
        subdomains = set()
        
        try:
            # Dictionary-based subdomain discovery
            common_subdomains = [
                'www', 'mail', 'ftp', 'admin', 'test', 'dev', 'staging', 'api',
                'app', 'cdn', 'blog', 'shop', 'store', 'support', 'help',
                'secure', 'portal', 'member', 'vpn', 'remote', 'dashboard'
            ]
            
            for subdomain in common_subdomains:
                full_domain = f"{subdomain}.{domain}"
                try:
                    socket.gethostbyname(full_domain)
                    subdomains.add(full_domain)
                except socket.gaierror:
                    continue
            
            # Certificate Transparency logs (simplified)
            # In production, would query CT logs APIs
            
        except Exception as e:
            self.logger.error(f"Subdomain discovery error for {domain}: {e}")
        
        return list(subdomains)


# Export main classes
__all__ = [
    'AdvancedDatabaseSecurityPlugin',
    'AdvancedOSINTAutomationFramework',
    'DatabaseTarget',
    'OSINTTarget',
    'DatabaseAssessmentResult',
    'OSINTResult'
]

if __name__ == "__main__":
    # Test the database security and OSINT framework
    config = {
        'shodan_api_key': '',
        'virustotal_api_key': '',
        'censys_api_key': ''
    }
    
    # Test Database Security Plugin
    db_plugin = AdvancedDatabaseSecurityPlugin(config)
    
    test_db_target = DatabaseTarget(
        host="localhost",
        port=3306,
        database_type="mysql",
        database_name="testdb"
    )
    
    print("Testing Database Security Plugin...")
    db_result = db_plugin.comprehensive_database_assessment(test_db_target)
    print(f"Database assessment completed: {len(db_result.vulnerabilities)} vulnerabilities found")
    print(f"Risk score: {db_result.risk_score:.1f}/10.0")
    
    # Test OSINT Framework
    osint_framework = AdvancedOSINTAutomationFramework(config)
    
    test_osint_targets = [
        OSINTTarget(target_type="domain", target_value="example.com")
    ]
    
    print("\nTesting OSINT Framework...")
    osint_result = osint_framework.comprehensive_osint_assessment(test_osint_targets)
    print(f"OSINT investigation completed with confidence: {osint_result.confidence_score:.2f}")
    print(f"Sources used: {len(osint_result.sources_used)}")
    
    print("\nDatabase Security & OSINT Framework test completed successfully!")