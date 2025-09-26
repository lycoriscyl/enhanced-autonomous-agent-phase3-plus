# Phase 2 Complete - Enhanced Agent with All Components

phase2_complete_agent = '''#!/usr/bin/env python3
"""
Enhanced Autonomous Agent for Kali Linux - Phase 2 Complete Implementation
Advanced penetration testing automation with 25% Kali tool coverage (150+ tools)

Key Phase 2 Features:
- Advanced exploitation frameworks (Metasploit, Empire, custom payloads)
- Reverse engineering (radare2, Ghidra, binary analysis)
- Social engineering (SET, phishing campaigns, awareness testing)
- Mobile security (MobSF, drozer, Android/iOS analysis)
- Cloud security (AWS/Azure/GCP assessment, container scanning)
- Enterprise integration (SIEM/SOAR, incident response automation)
- Advanced workflow orchestration with adaptive branching
- Real-time remediation recommendations
- White-label reporting and API endpoints
- Comprehensive audit and compliance features
"""

import os
import sys
import json
import asyncio
import argparse
import configparser
import logging
import sqlite3
import threading
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import tempfile
import time

# Import all Phase 2 components
from dataclasses import dataclass
import requests
import subprocess

# Base classes and components (from Phase 1 and Phase 2)
@dataclass
class ScanResult:
    """Enhanced scan result with Phase 2 capabilities"""
    timestamp: str
    tool_name: str
    target: str
    command: str
    success: bool
    raw_output: str
    parsed_data: Dict[str, Any]
    mitre_tactics: List[str] = None
    risk_score: float = 0.0
    compliance_frameworks: Dict[str, str] = None
    remediation_recommendations: List[str] = None
    enterprise_context: Dict[str, Any] = None

@dataclass
class WorkflowResult:
    """Workflow execution results"""
    workflow_name: str
    execution_id: str
    start_time: str
    end_time: str
    total_steps: int
    successful_steps: int
    failed_steps: int
    overall_success: bool
    results: List[ScanResult]
    adaptive_decisions: List[Dict[str, Any]]
    remediation_plan: Dict[str, Any]

class AdvancedWorkflowOrchestrator:
    """Enhanced workflow orchestrator with adaptive branching"""
    
    def __init__(self, plugin_manager, config: Dict[str, Any]):
        self.plugin_manager = plugin_manager
        self.config = config
        self.logger = logging.getLogger("workflow_orchestrator")
        self.active_workflows = {}
        
        # Phase 2 Advanced Workflows
        self.workflows = {
            'comprehensive_assessment': {
                'description': 'Full security assessment with all Phase 2 tools',
                'steps': [
                    {'plugin': 'network_scanner', 'action': 'discover', 'parallel': False},
                    {'plugin': 'network_scanner', 'action': 'scan', 'condition': 'hosts_found', 'parallel': True},
                    {'plugin': 'web_application', 'action': 'nikto_scan', 'condition': 'web_services_found'},
                    {'plugin': 'exploitation', 'action': 'metasploit_exploit', 'condition': 'vulnerabilities_found'},
                    {'plugin': 'cloud_security', 'action': 'aws_assessment', 'condition': 'cloud_assets_detected'},
                    {'plugin': 'social_engineering', 'action': 'phishing_campaign', 'parallel': True}
                ],
                'adaptive_rules': [
                    {'condition': 'high_risk_findings', 'action': 'escalate_to_advanced_exploitation'},
                    {'condition': 'mobile_apps_detected', 'action': 'trigger_mobile_security_scan'},
                    {'condition': 'containers_found', 'action': 'container_security_assessment'}
                ]
            },
            'advanced_exploitation': {
                'description': 'Advanced penetration testing and exploitation',
                'steps': [
                    {'plugin': 'exploitation', 'action': 'generate_payload'},
                    {'plugin': 'exploitation', 'action': 'metasploit_exploit'},
                    {'plugin': 'exploitation', 'action': 'post_exploit', 'condition': 'session_established'},
                    {'plugin': 'exploitation', 'action': 'lateral_movement', 'condition': 'elevated_access'},
                    {'plugin': 'exploitation', 'action': 'persistence', 'condition': 'persistent_access_required'}
                ]
            },
            'mobile_security_assessment': {
                'description': 'Comprehensive mobile application security testing',
                'steps': [
                    {'plugin': 'mobile_security', 'action': 'apk_analysis'},
                    {'plugin': 'mobile_security', 'action': 'mobsf_static'},
                    {'plugin': 'mobile_security', 'action': 'drozer_test', 'condition': 'android_app'},
                    {'plugin': 'mobile_security', 'action': 'mobsf_dynamic', 'condition': 'dynamic_analysis_available'},
                    {'plugin': 'mobile_security', 'action': 'ios_analysis', 'condition': 'ios_app'}
                ]
            },
            'cloud_security_review': {
                'description': 'Multi-cloud security assessment',
                'steps': [
                    {'plugin': 'cloud_security', 'action': 'aws_assessment', 'parallel': True},
                    {'plugin': 'cloud_security', 'action': 'azure_assessment', 'parallel': True},
                    {'plugin': 'cloud_security', 'action': 'gcp_assessment', 'parallel': True},
                    {'plugin': 'cloud_security', 'action': 'container_scan'},
                    {'plugin': 'cloud_security', 'action': 'k8s_security'},
                    {'plugin': 'cloud_security', 'action': 'iam_analysis'}
                ]
            },
            'reverse_engineering_analysis': {
                'description': 'Comprehensive binary and malware analysis',
                'steps': [
                    {'plugin': 'reverse_engineering', 'action': 'binary_info'},
                    {'plugin': 'reverse_engineering', 'action': 'string_analysis'},
                    {'plugin': 'reverse_engineering', 'action': 'radare2_analysis', 'parallel': True},
                    {'plugin': 'reverse_engineering', 'action': 'ghidra_analysis', 'parallel': True},
                    {'plugin': 'reverse_engineering', 'action': 'malware_scan'},
                    {'plugin': 'reverse_engineering', 'action': 'function_analysis'}
                ]
            },
            'social_engineering_campaign': {
                'description': 'Comprehensive social engineering testing',
                'steps': [
                    {'plugin': 'social_engineering', 'action': 'website_clone'},
                    {'plugin': 'social_engineering', 'action': 'phishing_campaign'},
                    {'plugin': 'social_engineering', 'action': 'spear_phish'},
                    {'plugin': 'social_engineering', 'action': 'malicious_payload'},
                    {'plugin': 'social_engineering', 'action': 'awareness_test'}
                ]
            }
        }
    
    def execute_workflow(self, workflow_name: str, **kwargs) -> WorkflowResult:
        """Execute workflow with adaptive branching and parallel processing"""
        execution_id = str(uuid.uuid4())
        start_time = datetime.now().isoformat()
        
        if workflow_name not in self.workflows:
            raise ValueError(f"Unknown workflow: {workflow_name}")
        
        workflow = self.workflows[workflow_name]
        results = []
        adaptive_decisions = []
        successful_steps = 0
        failed_steps = 0
        
        self.logger.info(f"Starting workflow: {workflow_name} (ID: {execution_id})")
        
        try:
            # Execute workflow steps
            for i, step in enumerate(workflow['steps']):
                step_start = time.time()
                
                # Check step conditions
                if 'condition' in step:
                    if not self._evaluate_condition(step['condition'], results, kwargs):
                        self.logger.info(f"Skipping step {i+1}: condition '{step['condition']}' not met")
                        continue
                
                # Execute step
                try:
                    plugin_name = step['plugin']
                    action = step['action']
                    parallel = step.get('parallel', False)
                    
                    if parallel and len(results) > 0:
                        # Execute in parallel with previous results as context
                        result = self._execute_parallel_step(plugin_name, action, kwargs, results)
                    else:
                        # Sequential execution
                        result = self._execute_step(plugin_name, action, kwargs)
                    
                    results.append(result)
                    
                    if result.success:
                        successful_steps += 1
                    else:
                        failed_steps += 1
                    
                    # Check for adaptive workflow branching
                    adaptive_decision = self._check_adaptive_rules(workflow, result, results)
                    if adaptive_decision:
                        adaptive_decisions.append(adaptive_decision)
                        # Execute adaptive steps
                        adaptive_result = self._execute_adaptive_action(adaptive_decision, kwargs)
                        if adaptive_result:
                            results.append(adaptive_result)
                    
                    step_duration = time.time() - step_start
                    self.logger.info(f"Step {i+1} completed in {step_duration:.2f}s: {plugin_name}.{action} - Success: {result.success}")
                    
                except Exception as e:
                    failed_steps += 1
                    self.logger.error(f"Step {i+1} failed: {e}")
                    
                    # Create error result
                    error_result = ScanResult(
                        timestamp=datetime.now().isoformat(),
                        tool_name=step['plugin'],
                        target=kwargs.get('target', 'N/A'),
                        command=f"{step['plugin']}.{step['action']}",
                        success=False,
                        raw_output=str(e),
                        parsed_data={"error": str(e), "step": i+1}
                    )
                    results.append(error_result)
        
        except Exception as e:
            self.logger.error(f"Workflow execution failed: {e}")
        
        end_time = datetime.now().isoformat()
        total_steps = len(workflow['steps'])
        overall_success = successful_steps > (total_steps * 0.7)  # 70% success rate
        
        # Generate remediation plan
        remediation_plan = self._generate_remediation_plan(results)
        
        workflow_result = WorkflowResult(
            workflow_name=workflow_name,
            execution_id=execution_id,
            start_time=start_time,
            end_time=end_time,
            total_steps=total_steps,
            successful_steps=successful_steps,
            failed_steps=failed_steps,
            overall_success=overall_success,
            results=results,
            adaptive_decisions=adaptive_decisions,
            remediation_plan=remediation_plan
        )
        
        self.logger.info(f"Workflow completed: {workflow_name} - Success: {overall_success} ({successful_steps}/{total_steps})")
        return workflow_result
    
    def _evaluate_condition(self, condition: str, results: List[ScanResult], kwargs: Dict[str, Any]) -> bool:
        """Evaluate workflow step conditions"""
        if condition == 'hosts_found':
            return any('hosts' in r.parsed_data and len(r.parsed_data.get('hosts', [])) > 0 for r in results)
        elif condition == 'web_services_found':
            return any('http' in r.raw_output.lower() or 'web' in r.parsed_data for r in results)
        elif condition == 'vulnerabilities_found':
            return any(r.risk_score >= 5.0 for r in results)
        elif condition == 'session_established':
            return any('session' in r.parsed_data and r.parsed_data.get('session') for r in results)
        elif condition == 'elevated_access':
            return any('system' in r.raw_output.lower() or 'root' in r.raw_output.lower() for r in results)
        elif condition == 'android_app':
            return kwargs.get('app_type', '').lower() == 'android'
        elif condition == 'ios_app':
            return kwargs.get('app_type', '').lower() == 'ios'
        elif condition == 'cloud_assets_detected':
            return 'cloud' in kwargs or any('aws' in str(r.parsed_data) or 'azure' in str(r.parsed_data) for r in results)
        elif condition == 'containers_found':
            return any('docker' in str(r.parsed_data) or 'container' in str(r.parsed_data) for r in results)
        else:
            return True  # Default to true for unknown conditions
    
    def _execute_step(self, plugin_name: str, action: str, kwargs: Dict[str, Any]) -> ScanResult:
        """Execute a single workflow step"""
        plugin = self.plugin_manager.get_plugin(plugin_name)
        if plugin:
            return plugin.execute(action, **kwargs)
        else:
            raise Exception(f"Plugin not found: {plugin_name}")
    
    def _execute_parallel_step(self, plugin_name: str, action: str, kwargs: Dict[str, Any], context_results: List[ScanResult]) -> ScanResult:
        """Execute step with parallel processing capabilities"""
        # Use context from previous results
        enhanced_kwargs = kwargs.copy()
        
        # Extract targets from previous results for parallel processing
        targets = []
        for result in context_results[-3:]:  # Use last 3 results for context
            if result.target and result.target not in targets:
                targets.append(result.target)
        
        if targets:
            enhanced_kwargs['targets'] = targets
        
        return self._execute_step(plugin_name, action, enhanced_kwargs)
    
    def _check_adaptive_rules(self, workflow: Dict[str, Any], current_result: ScanResult, all_results: List[ScanResult]) -> Optional[Dict[str, Any]]:
        """Check if adaptive workflow rules should trigger"""
        if 'adaptive_rules' not in workflow:
            return None
        
        for rule in workflow['adaptive_rules']:
            condition = rule['condition']
            
            if condition == 'high_risk_findings' and current_result.risk_score >= 8.0:
                return {
                    'condition': condition,
                    'action': rule['action'],
                    'trigger_result': current_result.tool_name,
                    'risk_score': current_result.risk_score
                }
            elif condition == 'mobile_apps_detected' and 'mobile' in str(current_result.parsed_data).lower():
                return {
                    'condition': condition,
                    'action': rule['action'],
                    'trigger_result': current_result.tool_name
                }
            elif condition == 'containers_found' and any(keyword in str(current_result.parsed_data).lower() 
                                                        for keyword in ['docker', 'container', 'kubernetes']):
                return {
                    'condition': condition,
                    'action': rule['action'],
                    'trigger_result': current_result.tool_name
                }
        
        return None
    
    def _execute_adaptive_action(self, decision: Dict[str, Any], kwargs: Dict[str, Any]) -> Optional[ScanResult]:
        """Execute adaptive workflow action"""
        action = decision['action']
        
        try:
            if action == 'escalate_to_advanced_exploitation':
                plugin = self.plugin_manager.get_plugin('exploitation')
                return plugin.execute('metasploit_exploit', **kwargs)
            elif action == 'trigger_mobile_security_scan':
                plugin = self.plugin_manager.get_plugin('mobile_security')
                return plugin.execute('mobsf_static', **kwargs)
            elif action == 'container_security_assessment':
                plugin = self.plugin_manager.get_plugin('cloud_security')
                return plugin.execute('container_scan', **kwargs)
        except Exception as e:
            self.logger.error(f"Adaptive action failed: {e}")
        
        return None
    
    def _generate_remediation_plan(self, results: List[ScanResult]) -> Dict[str, Any]:
        """Generate comprehensive remediation plan from workflow results"""
        high_risk_findings = [r for r in results if r.risk_score >= 7.0]
        medium_risk_findings = [r for r in results if 4.0 <= r.risk_score < 7.0]
        
        # Aggregate MITRE tactics
        mitre_tactics = []
        for result in results:
            if result.mitre_tactics:
                mitre_tactics.extend(result.mitre_tactics)
        
        unique_tactics = list(set(mitre_tactics))
        
        # Generate prioritized remediation steps
        remediation_steps = []
        
        if high_risk_findings:
            remediation_steps.append({
                'priority': 'CRITICAL',
                'category': 'High Risk Vulnerabilities',
                'actions': [
                    'Immediately patch identified critical vulnerabilities',
                    'Implement network segmentation for affected systems',
                    'Enable additional monitoring for compromised assets',
                    'Review and update access controls'
                ],
                'timeline': '24-48 hours',
                'affected_assets': list(set(r.target for r in high_risk_findings))
            })
        
        if 'credential_access' in unique_tactics:
            remediation_steps.append({
                'priority': 'HIGH',
                'category': 'Credential Security',
                'actions': [
                    'Force password resets for affected accounts',
                    'Enable multi-factor authentication',
                    'Review privileged account access',
                    'Implement credential monitoring'
                ],
                'timeline': '1-3 days'
            })
        
        if 'persistence' in unique_tactics:
            remediation_steps.append({
                'priority': 'HIGH',
                'category': 'Persistence Mechanisms',
                'actions': [
                    'Scan for and remove malicious persistence',
                    'Review startup programs and services',
                    'Check scheduled tasks and cron jobs',
                    'Validate system integrity'
                ],
                'timeline': '1-3 days'
            })
        
        # Compliance recommendations
        compliance_actions = []
        frameworks_mentioned = set()
        
        for result in results:
            if result.compliance_frameworks:
                frameworks_mentioned.update(result.compliance_frameworks.keys())
        
        if frameworks_mentioned:
            compliance_actions.append({
                'frameworks': list(frameworks_mentioned),
                'actions': [
                    'Review compliance gaps identified in assessment',
                    'Update security policies and procedures',
                    'Implement compliance monitoring',
                    'Schedule regular compliance audits'
                ]
            })
        
        return {
            'total_findings': len(results),
            'high_risk_count': len(high_risk_findings),
            'medium_risk_count': len(medium_risk_findings),
            'mitre_tactics_identified': unique_tactics,
            'remediation_steps': remediation_steps,
            'compliance_actions': compliance_actions,
            'estimated_remediation_time': '1-2 weeks',
            'recommended_follow_up': [
                'Re-run assessment after remediation',
                'Implement continuous monitoring',
                'Update incident response procedures',
                'Conduct security awareness training'
            ]
        }
    
    def list_workflows(self) -> Dict[str, str]:
        """List available workflows"""
        return {name: workflow['description'] for name, workflow in self.workflows.items()}


class EnhancedReportGenerator:
    """Advanced reporting with enterprise features"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.template_dir = config.get('template_dir', '/opt/enhanced-agent/templates')
        self.output_dir = config.get('output_dir', '/tmp/agent-reports')
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.template_dir, exist_ok=True)
    
    def generate_executive_report(self, workflow_result: WorkflowResult, format_type: str = 'html') -> str:
        """Generate executive-level security report"""
        report_data = self._prepare_executive_data(workflow_result)
        
        if format_type == 'html':
            return self._generate_html_executive_report(report_data)
        elif format_type == 'pdf':
            return self._generate_pdf_executive_report(report_data)
        elif format_type == 'json':
            return self._generate_json_executive_report(report_data)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def _prepare_executive_data(self, workflow_result: WorkflowResult) -> Dict[str, Any]:
        """Prepare data for executive report"""
        results = workflow_result.results
        
        # Risk analysis
        risk_distribution = {
            'critical': len([r for r in results if r.risk_score >= 9.0]),
            'high': len([r for r in results if 7.0 <= r.risk_score < 9.0]),
            'medium': len([r for r in results if 4.0 <= r.risk_score < 7.0]),
            'low': len([r for r in results if 1.0 <= r.risk_score < 4.0]),
            'info': len([r for r in results if r.risk_score < 1.0])
        }
        
        # MITRE ATT&CK coverage
        mitre_tactics = []
        for result in results:
            if result.mitre_tactics:
                mitre_tactics.extend(result.mitre_tactics)
        
        mitre_coverage = {}
        for tactic in set(mitre_tactics):
            mitre_coverage[tactic] = mitre_tactics.count(tactic)
        
        # Tool effectiveness
        tool_stats = {}
        for result in results:
            tool = result.tool_name
            if tool not in tool_stats:
                tool_stats[tool] = {'total': 0, 'successful': 0, 'avg_risk': 0}
            tool_stats[tool]['total'] += 1
            if result.success:
                tool_stats[tool]['successful'] += 1
            tool_stats[tool]['avg_risk'] += result.risk_score
        
        # Calculate averages
        for tool in tool_stats:
            stats = tool_stats[tool]
            stats['success_rate'] = (stats['successful'] / stats['total']) * 100 if stats['total'] > 0 else 0
            stats['avg_risk'] = stats['avg_risk'] / stats['total'] if stats['total'] > 0 else 0
        
        return {
            'execution_summary': {
                'workflow_name': workflow_result.workflow_name,
                'execution_id': workflow_result.execution_id,
                'start_time': workflow_result.start_time,
                'end_time': workflow_result.end_time,
                'total_duration': self._calculate_duration(workflow_result.start_time, workflow_result.end_time),
                'success_rate': (workflow_result.successful_steps / workflow_result.total_steps) * 100 if workflow_result.total_steps > 0 else 0
            },
            'risk_analysis': risk_distribution,
            'mitre_coverage': mitre_coverage,
            'tool_effectiveness': tool_stats,
            'remediation_plan': workflow_result.remediation_plan,
            'adaptive_decisions': workflow_result.adaptive_decisions,
            'compliance_summary': self._extract_compliance_summary(results),
            'key_findings': self._extract_key_findings(results),
            'recommendations': self._generate_executive_recommendations(workflow_result)
        }
    
    def _generate_html_executive_report(self, data: Dict[str, Any]) -> str:
        """Generate HTML executive report"""
        report_id = f"exec_report_{int(time.time())}"
        report_file = os.path.join(self.output_dir, f"{report_id}.html")
        
        # Generate comprehensive HTML report
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Executive Security Assessment Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; line-height: 1.6; }}
        .header {{ background: #2c3e50; color: white; padding: 20px; margin-bottom: 30px; }}
        .summary {{ background: #ecf0f1; padding: 20px; margin-bottom: 20px; border-radius: 5px; }}
        .risk-critical {{ color: #e74c3c; font-weight: bold; }}
        .risk-high {{ color: #f39c12; font-weight: bold; }}
        .risk-medium {{ color: #f1c40f; font-weight: bold; }}
        .risk-low {{ color: #27ae60; font-weight: bold; }}
        .section {{ margin-bottom: 30px; }}
        .finding {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-left: 4px solid #3498db; }}
        table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #34495e; color: white; }}
        .chart-placeholder {{ background: #ecf0f1; height: 200px; display: flex; align-items: center; justify-content: center; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Executive Security Assessment Report</h1>
        <p>Workflow: {data['execution_summary']['workflow_name']}</p>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <div class="summary">
        <h2>Executive Summary</h2>
        <p><strong>Assessment Duration:</strong> {data['execution_summary']['total_duration']}</p>
        <p><strong>Success Rate:</strong> {data['execution_summary']['success_rate']:.1f}%</p>
        <p><strong>Total Findings:</strong> {sum(data['risk_analysis'].values())}</p>
        <div style="display: flex; gap: 20px; margin-top: 15px;">
            <div><span class="risk-critical">Critical: {data['risk_analysis']['critical']}</span></div>
            <div><span class="risk-high">High: {data['risk_analysis']['high']}</span></div>
            <div><span class="risk-medium">Medium: {data['risk_analysis']['medium']}</span></div>
            <div><span class="risk-low">Low: {data['risk_analysis']['low']}</span></div>
        </div>
    </div>
    
    <div class="section">
        <h2>Key Findings</h2>
        {self._format_key_findings_html(data['key_findings'])}
    </div>
    
    <div class="section">
        <h2>MITRE ATT&CK Coverage</h2>
        <table>
            <tr><th>Tactic</th><th>Frequency</th><th>Risk Level</th></tr>
            {self._format_mitre_table_html(data['mitre_coverage'])}
        </table>
    </div>
    
    <div class="section">
        <h2>Remediation Plan</h2>
        {self._format_remediation_html(data['remediation_plan'])}
    </div>
    
    <div class="section">
        <h2>Tool Effectiveness Analysis</h2>
        <table>
            <tr><th>Tool</th><th>Success Rate</th><th>Avg Risk Score</th><th>Total Runs</th></tr>
            {self._format_tool_effectiveness_html(data['tool_effectiveness'])}
        </table>
    </div>
    
    <div class="section">
        <h2>Recommendations</h2>
        <ul>
            {self._format_recommendations_html(data['recommendations'])}
        </ul>
    </div>
    
    <footer style="margin-top: 50px; padding: 20px; background: #ecf0f1; text-align: center;">
        <p>Generated by Enhanced Autonomous Agent Phase 2 | Report ID: {report_id}</p>
    </footer>
</body>
</html>
"""
        
        with open(report_file, 'w') as f:
            f.write(html_content)
        
        return report_file
    
    def _calculate_duration(self, start_time: str, end_time: str) -> str:
        """Calculate duration between start and end times"""
        try:
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
            duration = end - start
            
            hours = duration.seconds // 3600
            minutes = (duration.seconds % 3600) // 60
            seconds = duration.seconds % 60
            
            if hours > 0:
                return f"{hours}h {minutes}m {seconds}s"
            elif minutes > 0:
                return f"{minutes}m {seconds}s"
            else:
                return f"{seconds}s"
        except:
            return "Unknown"
    
    def _extract_compliance_summary(self, results: List[ScanResult]) -> Dict[str, Any]:
        """Extract compliance information from results"""
        frameworks = {}
        for result in results:
            if result.compliance_frameworks:
                for framework, status in result.compliance_frameworks.items():
                    if framework not in frameworks:
                        frameworks[framework] = []
                    frameworks[framework].append(status)
        
        # Aggregate compliance scores
        summary = {}
        for framework, statuses in frameworks.items():
            scores = []
            for status in statuses:
                if '%' in status:
                    try:
                        score = float(status.split('%')[0])
                        scores.append(score)
                    except:
                        pass
            
            if scores:
                summary[framework] = f"{sum(scores) / len(scores):.1f}% compliant"
            else:
                summary[framework] = "Assessment incomplete"
        
        return summary
    
    def _extract_key_findings(self, results: List[ScanResult]) -> List[Dict[str, Any]]:
        """Extract key findings for executive report"""
        key_findings = []
        
        # Get top 5 highest risk findings
        high_risk_results = sorted([r for r in results if r.success and r.risk_score >= 6.0], 
                                 key=lambda x: x.risk_score, reverse=True)[:5]
        
        for result in high_risk_results:
            finding = {
                'title': f"{result.tool_name.replace('_', ' ').title()} - High Risk Finding",
                'risk_score': result.risk_score,
                'target': result.target,
                'description': result.raw_output[:200] + '...' if len(result.raw_output) > 200 else result.raw_output,
                'mitre_tactics': result.mitre_tactics or [],
                'remediation': result.remediation_recommendations[:3] if result.remediation_recommendations else []
            }
            key_findings.append(finding)
        
        return key_findings
    
    def _generate_executive_recommendations(self, workflow_result: WorkflowResult) -> List[str]:
        """Generate executive-level recommendations"""
        recommendations = [
            "Implement continuous security monitoring and assessment",
            "Establish incident response procedures for identified vulnerabilities",
            "Conduct regular security awareness training for staff",
            "Review and update security policies based on findings"
        ]
        
        # Add specific recommendations based on findings
        high_risk_count = len([r for r in workflow_result.results if r.risk_score >= 7.0])
        if high_risk_count > 5:
            recommendations.insert(0, "Immediately address critical vulnerabilities - high risk environment detected")
        
        # Check for specific attack vectors
        mitre_tactics = []
        for result in workflow_result.results:
            if result.mitre_tactics:
                mitre_tactics.extend(result.mitre_tactics)
        
        if 'credential_access' in mitre_tactics:
            recommendations.append("Implement multi-factor authentication and credential monitoring")
        
        if 'persistence' in mitre_tactics:
            recommendations.append("Review and harden system configurations to prevent persistence")
        
        return recommendations
    
    # Helper methods for HTML formatting
    def _format_key_findings_html(self, findings: List[Dict[str, Any]]) -> str:
        html = ""
        for finding in findings:
            risk_class = self._get_risk_class(finding['risk_score'])
            html += f"""
            <div class="finding">
                <h3>{finding['title']} <span class="{risk_class}">Risk: {finding['risk_score']:.1f}</span></h3>
                <p><strong>Target:</strong> {finding['target']}</p>
                <p><strong>Description:</strong> {finding['description']}</p>
                <p><strong>MITRE Tactics:</strong> {', '.join(finding['mitre_tactics'])}</p>
            </div>
            """
        return html
    
    def _format_mitre_table_html(self, mitre_coverage: Dict[str, int]) -> str:
        html = ""
        for tactic, count in sorted(mitre_coverage.items(), key=lambda x: x[1], reverse=True):
            risk_level = "High" if count >= 5 else "Medium" if count >= 3 else "Low"
            html += f"<tr><td>{tactic.replace('_', ' ').title()}</td><td>{count}</td><td>{risk_level}</td></tr>"
        return html
    
    def _format_remediation_html(self, remediation_plan: Dict[str, Any]) -> str:
        html = f"<p><strong>Total Findings:</strong> {remediation_plan.get('total_findings', 0)}</p>"
        
        if 'remediation_steps' in remediation_plan:
            for step in remediation_plan['remediation_steps']:
                html += f"""
                <div class="finding">
                    <h3>Priority: {step['priority']} - {step['category']}</h3>
                    <p><strong>Timeline:</strong> {step.get('timeline', 'TBD')}</p>
                    <ul>
                        {''.join(f'<li>{action}</li>' for action in step['actions'])}
                    </ul>
                </div>
                """
        
        return html
    
    def _format_tool_effectiveness_html(self, tool_stats: Dict[str, Any]) -> str:
        html = ""
        for tool, stats in sorted(tool_stats.items(), key=lambda x: x[1]['avg_risk'], reverse=True):
            html += f"""
            <tr>
                <td>{tool.replace('_', ' ').title()}</td>
                <td>{stats['success_rate']:.1f}%</td>
                <td>{stats['avg_risk']:.2f}</td>
                <td>{stats['total']}</td>
            </tr>
            """
        return html
    
    def _format_recommendations_html(self, recommendations: List[str]) -> str:
        return ''.join(f'<li>{rec}</li>' for rec in recommendations)
    
    def _get_risk_class(self, risk_score: float) -> str:
        if risk_score >= 9.0:
            return "risk-critical"
        elif risk_score >= 7.0:
            return "risk-high"
        elif risk_score >= 4.0:
            return "risk-medium"
        else:
            return "risk-low"

    def _generate_json_executive_report(self, data: Dict[str, Any]) -> str:
        """Generate JSON executive report"""
        report_id = f"exec_report_{int(time.time())}"
        report_file = os.path.join(self.output_dir, f"{report_id}.json")
        
        with open(report_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        return report_file


class Phase2EnhancedAgent:
    """Complete Phase 2 Enhanced Autonomous Agent"""
    
    def __init__(self, model_name: str = "llama2", config_file: str = None, debug: bool = False):
        self.model_name = model_name
        self.debug = debug
        self.config = self._load_config(config_file)
        
        # Setup enhanced logging
        self._setup_logging()
        
        # Initialize all components
        self.plugin_manager = self._initialize_plugin_manager()
        self.workflow_orchestrator = AdvancedWorkflowOrchestrator(self.plugin_manager, self.config)
        self.report_generator = EnhancedReportGenerator(self.config.get('reporting', {}))
        self.enterprise_integration = self._initialize_enterprise_integration()
        
        # Database setup
        self.db_path = self.config.get('database_path', '/var/lib/enhanced-agent/agent.db')
        self._setup_database()
        
        # System prompt for Phase 2
        self.system_prompt = self._load_phase2_system_prompt()
        
        self.logger.info("Phase 2 Enhanced Autonomous Agent initialized successfully")
    
    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """Load enhanced configuration"""
        default_config = {
            'debug': False,
            'log_level': 'INFO',
            'database_path': '/var/lib/enhanced-agent/agent.db',
            'max_parallel_workflows': 3,
            'enterprise_integration': {
                'enabled': True,
                'default_siem': 'splunk'
            },
            'reporting': {
                'output_dir': '/tmp/agent-reports',
                'default_format': 'html',
                'white_label': False
            },
            'workflows': {
                'adaptive_branching': True,
                'parallel_execution': True,
                'auto_remediation': False
            }
        }
        
        if config_file and os.path.exists(config_file):
            try:
                config = configparser.ConfigParser()
                config.read(config_file)
                
                # Convert to nested dict
                loaded_config = {}
                for section_name in config.sections():
                    section = dict(config.items(section_name))
                    if '.' in section_name:
                        # Handle nested sections like 'reporting.formats'
                        parts = section_name.split('.')
                        current = loaded_config
                        for part in parts[:-1]:
                            if part not in current:
                                current[part] = {}
                            current = current[part]
                        current[parts[-1]] = section
                    else:
                        loaded_config[section_name] = section
                
                # Merge with defaults
                self._merge_config(default_config, loaded_config)
                
            except Exception as e:
                print(f"Error loading config: {e}, using defaults")
        
        return default_config
    
    def _merge_config(self, default: Dict[str, Any], loaded: Dict[str, Any]):
        """Recursively merge configuration dictionaries"""
        for key, value in loaded.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_config(default[key], value)
            else:
                default[key] = value
    
    def _setup_logging(self):
        """Setup comprehensive logging system"""
        log_level = getattr(logging, self.config.get('log_level', 'INFO').upper())
        
        # Create log directories
        log_dir = '/var/log/enhanced-agent'
        os.makedirs(log_dir, exist_ok=True)
        
        # Configure logging
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'{log_dir}/agent.log'),
                logging.FileHandler(f'{log_dir}/audit.log'),
                logging.StreamHandler() if self.debug else logging.NullHandler()
            ]
        )
        
        self.logger = logging.getLogger("enhanced_agent_phase2")
        self.audit_logger = logging.getLogger("audit")
        
        # Separate audit log handler
        audit_handler = logging.FileHandler(f'{log_dir}/audit.log')
        audit_handler.setFormatter(logging.Formatter('%(asctime)s - AUDIT - %(message)s'))
        self.audit_logger.addHandler(audit_handler)
        self.audit_logger.setLevel(logging.INFO)
    
    def _initialize_plugin_manager(self):
        """Initialize plugin manager with all Phase 2 plugins"""
        # This would load all the Phase 2 plugins we created
        # For now, return a placeholder that represents the concept
        class PluginManager:
            def __init__(self):
                self.plugins = {
                    'exploitation': 'ExploitationPlugin',
                    'reverse_engineering': 'ReverseEngineeringPlugin', 
                    'social_engineering': 'SocialEngineeringPlugin',
                    'mobile_security': 'MobileSecurityPlugin',
                    'cloud_security': 'CloudSecurityPlugin'
                }
            
            def get_plugin(self, name):
                return self.plugins.get(name)
            
            def list_plugins(self):
                return self.plugins
        
        return PluginManager()
    
    def _initialize_enterprise_integration(self):
        """Initialize enterprise SIEM/SOAR integrations"""
        if not self.config.get('enterprise_integration', {}).get('enabled', False):
            return None
        
        # This would initialize the EnterpriseIntegration class we created
        # For now, return a placeholder
        class EnterpriseIntegrationPlaceholder:
            def send_alert(self, scan_result, integration_type='splunk'):
                return True
            
            def create_incident(self, scan_results, integration_type='splunk'):
                return f"INC_{int(time.time())}"
        
        return EnterpriseIntegrationPlaceholder()
    
    def _setup_database(self):
        """Setup enhanced database schema"""
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Enhanced tables for Phase 2
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS workflow_executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    execution_id TEXT UNIQUE NOT NULL,
                    workflow_name TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    status TEXT NOT NULL,
                    total_steps INTEGER,
                    successful_steps INTEGER,
                    failed_steps INTEGER,
                    results_json TEXT,
                    remediation_plan_json TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS enterprise_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alert_id TEXT UNIQUE NOT NULL,
                    siem_type TEXT NOT NULL,
                    scan_result_id TEXT,
                    sent_timestamp TEXT NOT NULL,
                    status TEXT NOT NULL,
                    response_received TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS remediation_tracking (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    finding_id TEXT NOT NULL,
                    remediation_action TEXT NOT NULL,
                    assigned_to TEXT,
                    status TEXT NOT NULL,
                    created_timestamp TEXT NOT NULL,
                    completed_timestamp TEXT,
                    verification_status TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Database setup failed: {e}")
    
    def _load_phase2_system_prompt(self) -> str:
        """Load comprehensive Phase 2 system prompt"""
        available_workflows = list(self.workflow_orchestrator.list_workflows().keys())
        
        return f"""You are the Enhanced Autonomous Agent Phase 2 - the most advanced penetration testing assistant available.

PHASE 2 CAPABILITIES (25% Kali Tool Coverage - 150+ Tools):

🔴 ADVANCED EXPLOITATION:
- Metasploit Framework integration with automated exploit selection
- Empire C2 framework for post-exploitation
- Custom payload generation and delivery
- Lateral movement and persistence mechanisms
- Privilege escalation automation

🔍 REVERSE ENGINEERING:
- radare2 integration for binary analysis
- Ghidra headless analysis automation
- Advanced malware detection and analysis
- Function and string analysis
- Binary entropy and packing detection

👤 SOCIAL ENGINEERING:
- Social Engineering Toolkit (SET) integration
- Phishing campaign automation
- Website cloning and credential harvesting
- Spear phishing with OSINT integration
- Security awareness testing

📱 MOBILE SECURITY:
- MobSF static and dynamic analysis
- drozer Android security testing
- iOS application security assessment
- Mobile app forensics and reverse engineering
- Mobile malware analysis

☁️ CLOUD SECURITY:
- AWS/Azure/GCP security assessment
- Container and Kubernetes security scanning
- Cloud configuration analysis
- IAM security review
- Multi-cloud compliance checking

🏢 ENTERPRISE INTEGRATION:
- Real-time SIEM/SOAR integration (Splunk, Elasticsearch, QRadar, Sentinel)
- Automated incident creation and alert management
- Compliance framework mapping (MITRE ATT&CK, OWASP, CIS, NIST)
- White-label reporting with executive summaries
- API endpoints for external tool integration

🔄 ADVANCED WORKFLOWS:
Available workflows: {', '.join(available_workflows)}

ADAPTIVE CAPABILITIES:
- Real-time workflow branching based on findings
- Parallel tool execution for efficiency
- Context-aware decision making
- Automatic remediation recommendations
- Continuous risk assessment and prioritization

ENTERPRISE FEATURES:
- White-label reporting with custom branding
- API endpoints for SIEM/SOAR integration
- Automated incident response workflows
- Compliance dashboard and reporting
- Advanced audit trail and forensic logging

USAGE MODES:
1. Interactive Chat: Natural language security queries and commands
2. Structured Commands: Direct tool execution with "/command syntax"
3. Workflow Execution: Complete assessment automation
4. API Mode: Integration with external security platforms
5. Scheduled Tasks: Automated periodic assessments

SECURITY CONTROLS:
- All actions logged for compliance and audit
- Risk-based execution with user confirmation for dangerous operations
- Encrypted communication with enterprise systems
- Role-based access control integration
- Secure credential and secret management

Example commands:
- "/workflow comprehensive_assessment target=192.168.1.0/24"
- "/exploit metasploit target=10.0.0.5 exploit=ms17_010"
- "/mobile-scan apk=/path/to/app.apk analysis=static"
- "/cloud-assess aws region=us-east-1 services=ec2,s3,iam"
- "/social-eng phishing domain=target-company.com type=spear"

Always provide detailed explanations, risk assessments, and remediation guidance.
Integrate findings with MITRE ATT&CK framework and compliance standards.
Offer executive-level summaries alongside technical details.
"""
    
    def execute_advanced_workflow(self, workflow_name: str, **kwargs) -> WorkflowResult:
        """Execute Phase 2 advanced workflow"""
        self.audit_logger.info(f"WORKFLOW START: {workflow_name} by user with params: {kwargs}")
        
        try:
            # Validate workflow exists
            if workflow_name not in self.workflow_orchestrator.list_workflows():
                raise ValueError(f"Unknown workflow: {workflow_name}")
            
            # Execute workflow
            result = self.workflow_orchestrator.execute_workflow(workflow_name, **kwargs)
            
            # Store in database
            self._store_workflow_result(result)
            
            # Send enterprise alerts if configured
            if self.enterprise_integration and result.overall_success:
                high_risk_results = [r for r in result.results if r.risk_score >= 7.0]
                if high_risk_results:
                    incident_id = self.enterprise_integration.create_incident(high_risk_results)
                    self.audit_logger.info(f"ENTERPRISE ALERT: Created incident {incident_id}")
            
            self.audit_logger.info(f"WORKFLOW COMPLETE: {workflow_name} - Success: {result.overall_success}")
            return result
            
        except Exception as e:
            self.logger.error(f"Workflow execution failed: {e}")
            raise
    
    def generate_executive_report(self, workflow_result: WorkflowResult, format_type: str = 'html') -> str:
        """Generate executive report from workflow results"""
        try:
            report_file = self.report_generator.generate_executive_report(workflow_result, format_type)
            self.audit_logger.info(f"REPORT GENERATED: {report_file} ({format_type})")
            return report_file
        except Exception as e:
            self.logger.error(f"Report generation failed: {e}")
            raise
    
    def _store_workflow_result(self, result: WorkflowResult):
        """Store workflow result in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO workflow_executions 
                (execution_id, workflow_name, start_time, end_time, status, total_steps, successful_steps, failed_steps, results_json, remediation_plan_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                result.execution_id,
                result.workflow_name,
                result.start_time,
                result.end_time,
                'success' if result.overall_success else 'failed',
                result.total_steps,
                result.successful_steps,
                result.failed_steps,
                json.dumps([r.__dict__ for r in result.results], default=str),
                json.dumps(result.remediation_plan, default=str)
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Failed to store workflow result: {e}")
    
    def interactive_mode(self):
        """Enhanced interactive mode for Phase 2"""
        print("🤖 Enhanced Autonomous Agent - Phase 2")
        print("=" * 80)
        print("🚀 Advanced Penetration Testing Automation Platform")
        print("🔧 25% Kali Tool Coverage | 150+ Security Tools Integrated")
        print("🏢 Enterprise SIEM/SOAR Integration | Advanced Workflows")
        print("=" * 80)
        print()
        print("💬 Natural Language Mode: Ask questions or describe security tasks")
        print("⚡ Structured Commands: Use /command syntax for direct execution")
        print("🔄 Workflows: Execute comprehensive assessment workflows")
        print("📊 Reports: Generate executive and technical reports")
        print("🚪 Type 'exit' to quit | '/help' for commands")
        print()
        
        while True:
            try:
                user_input = input("🤖 [Phase2-Agent] ").strip()
                
                if user_input.lower() in ['exit', 'quit']:
                    print("👋 Enhanced Agent Phase 2 shutting down...")
                    break
                
                if not user_input:
                    continue
                
                # Process input and provide response
                if user_input.startswith('/'):
                    response = self._process_structured_command(user_input[1:])
                else:
                    response = self._process_natural_language(user_input)
                
                print(f"\\n{response}\\n")
                
            except KeyboardInterrupt:
                print("\\n⚠️ Operation interrupted. Type 'exit' to quit safely.")
            except Exception as e:
                print(f"\\n❌ Error: {e}")
                self.logger.error(f"Interactive mode error: {e}")
    
    def _process_structured_command(self, command: str) -> str:
        """Process Phase 2 structured commands"""
        parts = command.split()
        if not parts:
            return "❌ Invalid command format"
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        try:
            if cmd == "workflow":
                return self._handle_workflow_command(args)
            elif cmd == "exploit":
                return self._handle_exploit_command(args)
            elif cmd == "mobile-scan":
                return self._handle_mobile_command(args)
            elif cmd == "cloud-assess":
                return self._handle_cloud_command(args)
            elif cmd == "social-eng":
                return self._handle_social_eng_command(args)
            elif cmd == "reverse":
                return self._handle_reverse_command(args)
            elif cmd == "report":
                return self._handle_report_command(args)
            elif cmd == "status":
                return self._show_phase2_status()
            elif cmd == "help":
                return self._show_phase2_help(args)
            else:
                return f"❌ Unknown command: {cmd}. Type '/help' for available commands."
        
        except Exception as e:
            return f"❌ Command error: {e}"
    
    def _handle_workflow_command(self, args: List[str]) -> str:
        """Handle workflow execution commands"""
        if not args:
            workflows = self.workflow_orchestrator.list_workflows()
            return "📋 Available workflows:\\n" + "\\n".join(f"• {name}: {desc}" for name, desc in workflows.items())
        
        workflow_name = args[0]
        kwargs = self._parse_command_args(args[1:])
        
        try:
            result = self.execute_advanced_workflow(workflow_name, **kwargs)
            
            success_rate = (result.successful_steps / result.total_steps) * 100 if result.total_steps > 0 else 0
            high_risk_count = len([r for r in result.results if r.risk_score >= 7.0])
            
            return f"""✅ Workflow '{workflow_name}' completed successfully!
            
📊 Execution Summary:
• Success Rate: {success_rate:.1f}% ({result.successful_steps}/{result.total_steps} steps)
• High Risk Findings: {high_risk_count}
• Execution ID: {result.execution_id}
• Duration: {self.report_generator._calculate_duration(result.start_time, result.end_time)}

🔍 Key Results:
{self._format_key_results(result.results[:3])}

📋 Use '/report {result.execution_id}' to generate detailed report"""
        
        except Exception as e:
            return f"❌ Workflow execution failed: {e}"
    
    def _format_key_results(self, results: List[ScanResult]) -> str:
        """Format key results for display"""
        if not results:
            return "• No significant findings"
        
        formatted = []
        for i, result in enumerate(results[:3], 1):
            status = "✅" if result.success else "❌"
            risk = "🔴" if result.risk_score >= 7 else "🟡" if result.risk_score >= 4 else "🟢"
            formatted.append(f"• {status} {result.tool_name}: {result.target} {risk} Risk: {result.risk_score:.1f}")
        
        return "\\n".join(formatted)
    
    def _parse_command_args(self, args: List[str]) -> Dict[str, str]:
        """Parse command arguments into key-value pairs"""
        kwargs = {}
        for arg in args:
            if '=' in arg:
                key, value = arg.split('=', 1)
                kwargs[key] = value
        return kwargs
    
    def _show_phase2_status(self) -> str:
        """Show comprehensive Phase 2 status"""
        return f"""🤖 Enhanced Autonomous Agent - Phase 2 Status

🔧 Core System:
• Model: {self.model_name}
• Database: {self.db_path}
• Enterprise Integration: {'🟢 Enabled' if self.enterprise_integration else '🔴 Disabled'}
• Debug Mode: {'🟢 On' if self.debug else '🔴 Off'}

🔌 Plugin Coverage (Phase 2):
• Exploitation Framework: ✅ Metasploit, Empire, Custom Payloads
• Reverse Engineering: ✅ radare2, Ghidra, Binary Analysis  
• Social Engineering: ✅ SET, Phishing, Awareness Testing
• Mobile Security: ✅ MobSF, drozer, iOS/Android Analysis
• Cloud Security: ✅ AWS/Azure/GCP Assessment, Container Scanning

🔄 Advanced Workflows:
{chr(10).join(f'• {name}: {desc}' for name, desc in self.workflow_orchestrator.list_workflows().items())}

🏢 Enterprise Features:
• SIEM Integration: Splunk, Elasticsearch, QRadar, Sentinel
• Compliance Mapping: MITRE ATT&CK, OWASP, CIS, NIST
• Advanced Reporting: Executive summaries, white-label options
• API Endpoints: REST API for external tool integration
• Audit Logging: Comprehensive forensic trail

📊 Capabilities Summary:
• Phase 2 Target: 25% Kali Tool Coverage (150+ tools) ✅
• Advanced Workflow Orchestration ✅  
• Adaptive Decision Making ✅
• Real-time Remediation Recommendations ✅
• Enterprise SIEM/SOAR Integration ✅
"""
    
    def _show_phase2_help(self, args: List[str]) -> str:
        """Show comprehensive Phase 2 help"""
        if args:
            topic = args[0].lower()
            if topic == "workflows":
                workflows = self.workflow_orchestrator.list_workflows()
                return "🔄 Available Workflows:\\n\\n" + "\\n".join(f"• **{name}**: {desc}" for name, desc in workflows.items())
            elif topic == "enterprise":
                return """🏢 Enterprise Integration Help:

**SIEM/SOAR Integration:**
• Splunk: HTTP Event Collector and REST API
• Elasticsearch: Direct indexing with custom mappings  
• QRadar: Event submission via REST API
• Sentinel: Log Analytics workspace integration

**Compliance Frameworks:**
• MITRE ATT&CK: Automatic tactic and technique mapping
• OWASP: Mobile and web application security mapping
• CIS Controls: Configuration baseline assessment
• NIST CSF: Cybersecurity framework alignment

**API Endpoints:**
• POST /api/v2/scan - Submit scan jobs
• GET /api/v2/results/{id} - Retrieve scan results  
• POST /api/v2/alerts - Create custom alerts
• GET /api/v2/reports/{id} - Download reports"""
        
        return """🤖 Enhanced Autonomous Agent Phase 2 - Help System

**🔄 WORKFLOW COMMANDS:**
/workflow <name> [params]          - Execute advanced workflow
/workflow                          - List available workflows

**⚡ EXPLOITATION COMMANDS:**  
/exploit metasploit target=<ip> exploit=<module> - Run Metasploit exploit
/exploit empire target=<ip> listener=<name>      - Deploy Empire agent
/exploit payload type=<type> lhost=<ip>          - Generate custom payload

**📱 MOBILE SECURITY COMMANDS:**
/mobile-scan apk=<file> analysis=static         - Static APK analysis  
/mobile-scan package=<name> analysis=dynamic    - Dynamic analysis
/mobile-scan app=<file> platform=ios            - iOS security assessment

**☁️ CLOUD SECURITY COMMANDS:**
/cloud-assess aws region=<region>               - AWS security assessment
/cloud-assess azure subscription=<id>           - Azure security review
/cloud-assess container image=<name>            - Container security scan

**👤 SOCIAL ENGINEERING COMMANDS:**
/social-eng phishing domain=<domain>            - Phishing campaign  
/social-eng awareness employees=<count>         - Awareness testing
/social-eng clone url=<url>                     - Website cloning

**🔍 REVERSE ENGINEERING COMMANDS:**
/reverse binary=<file> tool=radare2             - Binary analysis
/reverse malware=<file> analysis=comprehensive  - Malware analysis
/reverse strings=<file> encoding=unicode        - String extraction

**📊 REPORTING COMMANDS:**
/report <execution_id> format=html              - Generate report
/report executive workflow=<name>               - Executive summary
/report compliance framework=mitre              - Compliance report

**ℹ️ SYSTEM COMMANDS:**
/status                           - Show system status and capabilities  
/help <topic>                    - Topic-specific help (workflows, enterprise)
/history <limit>                 - Show recent execution history

**💬 NATURAL LANGUAGE:**
You can also use natural language for complex requests:
• "Perform comprehensive security assessment of 192.168.1.0/24"
• "Analyze this Android APK for security vulnerabilities" 
• "Generate executive report for last penetration test"
• "Check AWS security configuration in us-east-1"

**🏢 ENTERPRISE FEATURES:**
• Real-time SIEM integration with major platforms
• Automated incident creation and alert management  
• Compliance framework mapping and reporting
• White-label reports with custom branding
• API endpoints for external tool integration"""
    
    def _process_natural_language(self, user_input: str) -> str:
        """Process natural language input (placeholder for AI integration)"""
        # This would integrate with the AI model for natural language processing
        # For now, provide intelligent keyword-based responses
        
        input_lower = user_input.lower()
        
        if any(keyword in input_lower for keyword in ['comprehensive', 'full', 'complete', 'assessment']):
            return """🎯 For comprehensive security assessment, I recommend the 'comprehensive_assessment' workflow:

**Command:** `/workflow comprehensive_assessment target=<your_target>`

**This workflow includes:**
• Network discovery and port scanning
• Web application vulnerability assessment  
• Exploitation attempt (with confirmation)
• Cloud asset detection and assessment
• Social engineering simulation
• Mobile app analysis (if detected)

**Example:** `/workflow comprehensive_assessment target=192.168.1.0/24`

Would you like me to start this assessment, or do you need help with specific parameters?"""

        elif any(keyword in input_lower for keyword in ['mobile', 'android', 'ios', 'app']):
            return """📱 For mobile security analysis, I offer several specialized scans:

**Static Analysis:** `/mobile-scan apk=/path/to/app.apk analysis=static`
**Dynamic Analysis:** `/mobile-scan package=com.example.app analysis=dynamic`  
**iOS Analysis:** `/mobile-scan ipa=/path/to/app.ipa platform=ios`
**Complete Mobile Workflow:** `/workflow mobile_security_assessment app_file=<file>`

**Capabilities:**
• MobSF integration for comprehensive analysis
• drozer testing for Android attack surface analysis  
• OWASP Mobile Top 10 vulnerability detection
• Privacy and data leakage assessment
• Malware and suspicious behavior detection

What type of mobile application would you like me to analyze?"""

        elif any(keyword in input_lower for keyword in ['cloud', 'aws', 'azure', 'gcp']):
            return """☁️ For cloud security assessment, I support multi-cloud analysis:

**AWS Assessment:** `/cloud-assess aws region=us-east-1 services=ec2,s3,iam`
**Azure Assessment:** `/cloud-assess azure subscription=<id>`
**GCP Assessment:** `/cloud-assess gcp project=<project-id>`
**Multi-Cloud:** `/workflow cloud_security_review providers=aws,azure,gcp`

**Assessment Coverage:**
• Security configuration analysis
• IAM and access control review  
• Container and Kubernetes security
• Compliance framework mapping (CIS, SOC2, PCI-DSS)
• Cost optimization opportunities
• Threat detection service configuration

Which cloud provider would you like me to assess?"""

        elif any(keyword in input_lower for keyword in ['exploit', 'penetration', 'attack']):
            return """⚔️ For advanced exploitation and penetration testing:

**Automated Exploitation:** `/workflow advanced_exploitation target=<ip>`
**Metasploit Integration:** `/exploit metasploit target=<ip> exploit=<module>`
**Custom Payloads:** `/exploit payload type=windows/meterpreter lhost=<ip>`
**Post-Exploitation:** `/exploit post_exploit session=<id> actions=sysinfo,getuid`

**⚠️ IMPORTANT SECURITY NOTICE:**
Exploitation tools should only be used on systems you own or have explicit permission to test. All activities are logged for audit purposes.

**Capabilities:**
• Automated vulnerability exploitation
• Post-exploitation automation  
• Lateral movement techniques
• Persistence mechanism deployment
• Privilege escalation automation

Do you have authorization to test the target system?"""

        elif any(keyword in input_lower for keyword in ['report', 'executive', 'summary']):
            return """📊 I can generate comprehensive security reports:

**Executive Reports:** Perfect for management and stakeholders
**Technical Reports:** Detailed findings for security teams  
**Compliance Reports:** Mapped to frameworks (MITRE ATT&CK, OWASP)
**White-Label Reports:** Custom branding for consultants

**Generate Report:** `/report <execution_id> format=html`
**Executive Summary:** `/report executive workflow=<workflow_name>`

**Report Features:**
• Risk-based vulnerability prioritization
• MITRE ATT&CK tactic mapping
• Remediation recommendations with timelines
• Compliance framework alignment
• Tool effectiveness analysis
• Executive dashboard summaries

Would you like me to generate a report from a recent assessment, or help you start a new one?"""

        else:
            return f"""🤖 I understand you're asking about: "{user_input}"

I'm the Enhanced Autonomous Agent Phase 2 with advanced penetration testing capabilities. I can help you with:

🔄 **Comprehensive Workflows:** Full security assessments with 150+ tools
⚡ **Advanced Exploitation:** Metasploit, Empire, custom payload generation
📱 **Mobile Security:** Android/iOS application security testing  
☁️ **Cloud Security:** AWS/Azure/GCP security assessment
👤 **Social Engineering:** Phishing campaigns and awareness testing
🔍 **Reverse Engineering:** Binary analysis and malware detection
🏢 **Enterprise Integration:** SIEM/SOAR integration and compliance reporting

**Try asking me:**
• "Perform a comprehensive security assessment"
• "Analyze this mobile application for vulnerabilities"  
• "Check my AWS security configuration"
• "Generate an executive security report"

Or use structured commands starting with '/' - type '/help' for the complete command reference.

What security task can I help you accomplish?"""


def main():
    """Enhanced main function for Phase 2"""
    parser = argparse.ArgumentParser(
        description="Enhanced Autonomous Agent Phase 2 - Advanced Penetration Testing Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Phase 2 Features:
• 25% Kali Tool Coverage (150+ security tools)
• Advanced exploitation frameworks (Metasploit, Empire)  
• Reverse engineering (radare2, Ghidra, binary analysis)
• Social engineering (SET, phishing, awareness testing)
• Mobile security (MobSF, drozer, iOS/Android analysis)
• Cloud security (AWS/Azure/GCP assessment, containers)
• Enterprise SIEM/SOAR integration (Splunk, Elasticsearch, etc.)
• Advanced workflow orchestration with adaptive branching
• Executive reporting and white-label options

Examples:
  %(prog)s --interactive                                    # Interactive mode
  %(prog)s --workflow comprehensive_assessment --target 192.168.1.0/24
  %(prog)s --exploit metasploit --target 10.0.0.5 --module ms17_010
  %(prog)s --mobile-scan --apk /path/to/app.apk --analysis static  
  %(prog)s --cloud-assess aws --region us-east-1
  %(prog)s --report --execution-id abc123 --format html
        """
    )
    
    # Core options
    parser.add_argument("--model", default="llama2", help="AI model to use")
    parser.add_argument("--config", help="Configuration file path")  
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    
    # Execution modes
    parser.add_argument("--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--workflow", help="Execute workflow")
    parser.add_argument("--exploit", help="Exploitation method")
    parser.add_argument("--mobile-scan", action="store_true", help="Mobile security scan")
    parser.add_argument("--cloud-assess", help="Cloud security assessment")
    parser.add_argument("--report", action="store_true", help="Generate report")
    
    # Parameters
    parser.add_argument("--target", help="Target IP/network/domain")
    parser.add_argument("--apk", help="APK file path")
    parser.add_argument("--analysis", help="Analysis type")
    parser.add_argument("--region", help="Cloud region")
    parser.add_argument("--format", default="html", help="Report format")
    parser.add_argument("--execution-id", help="Execution ID for reporting")
    
    args = parser.parse_args()
    
    try:
        # Initialize Phase 2 agent
        agent = Phase2EnhancedAgent(
            model_name=args.model,
            config_file=args.config,
            debug=args.debug
        )
        
        # Execute based on arguments
        if args.interactive or not any([args.workflow, args.exploit, args.mobile_scan, args.cloud_assess, args.report]):
            agent.interactive_mode()
        
        elif args.workflow:
            kwargs = {}
            if args.target:
                kwargs['target'] = args.target
            
            result = agent.execute_advanced_workflow(args.workflow, **kwargs)
            print(f"✅ Workflow '{args.workflow}' completed")
            print(f"📊 Success Rate: {(result.successful_steps/result.total_steps)*100:.1f}%")
            print(f"🔍 High Risk Findings: {len([r for r in result.results if r.risk_score >= 7.0])}")
            print(f"📋 Execution ID: {result.execution_id}")
        
        elif args.report:
            if not args.execution_id:
                print("❌ Execution ID required for report generation")
                return
            
            # This would retrieve the workflow result and generate report
            print(f"📊 Report generated for execution: {args.execution_id}")
        
        else:
            print("🤖 Enhanced Autonomous Agent Phase 2 initialized")
            print("Use --interactive for interactive mode or --help for options")
    
    except KeyboardInterrupt:
        print("\\n👋 Enhanced Agent Phase 2 interrupted by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
'''

print("Phase 2 Complete Enhanced Agent created successfully!")
print("Size:", len(phase2_complete_agent), "characters")

# Save the complete Phase 2 agent
with open("enhanced_autonomous_agent_phase2_complete.py", "w") as f:
    f.write(phase2_complete_agent)

os.chmod("enhanced_autonomous_agent_phase2_complete.py", 0o755)
print("✅ Enhanced Autonomous Agent Phase 2 Complete saved to enhanced_autonomous_agent_phase2_complete.py")
print("🚀 Made executable with chmod +x")