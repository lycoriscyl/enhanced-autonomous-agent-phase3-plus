# Phase 3 - Advanced AI Orchestration Engine
# Machine learning-driven vulnerability correlation and threat modeling

import numpy as np
import pandas as pd
import json
import asyncio
import logging
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import pickle
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx
from transformers import pipeline, AutoTokenizer, AutoModel
import torch
from collections import defaultdict, Counter
import requests
import time

@dataclass
class ThreatVector:
    """Advanced threat vector with ML scoring"""
    vector_id: str
    attack_type: str
    mitre_tactics: List[str]
    severity_score: float
    exploitability_score: float
    impact_score: float
    confidence_score: float
    indicators: List[str]
    related_cves: List[str]
    exploit_complexity: str
    prerequisites: List[str]

@dataclass 
class ContextualThreatModel:
    """AI-generated contextual threat model"""
    model_id: str
    target_profile: Dict[str, Any]
    threat_vectors: List[ThreatVector]
    attack_paths: List[List[str]]
    risk_matrix: Dict[str, float]
    mitigation_strategies: List[Dict[str, Any]]
    confidence_level: float
    generation_timestamp: str


class VulnerabilityCorrelationEngine:
    """Advanced ML-powered vulnerability correlation system"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("vuln_correlation")

        # ML Models
        self.similarity_model = None
        self.clustering_model = DBSCAN(eps=0.3, min_samples=2)
        self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
        self.risk_classifier = RandomForestClassifier(n_estimators=100, random_state=42)

        # NLP Components for CVE analysis
        self.tokenizer = None
        self.nlp_model = None
        self.semantic_analyzer = None

        # Knowledge bases
        self.cve_database = {}
        self.exploit_patterns = {}
        self.threat_intelligence = {}

        # Initialize components
        self._initialize_ml_models()
        self._load_threat_intelligence()

    def _initialize_ml_models(self):
        """Initialize machine learning models"""
        try:
            # Initialize NLP models for semantic analysis
            self.semantic_analyzer = pipeline(
                "feature-extraction",
                model="sentence-transformers/all-MiniLM-L6-v2",
                return_tensors="pt"
            )

            # Load pre-trained models if available
            try:
                with open('/opt/phase3-models/risk_classifier.pkl', 'rb') as f:
                    self.risk_classifier = pickle.load(f)
                self.logger.info("Loaded pre-trained risk classifier")
            except FileNotFoundError:
                self.logger.info("Training new risk classifier")
                self._train_risk_classifier()

        except Exception as e:
            self.logger.error(f"Error initializing ML models: {e}")

    def _load_threat_intelligence(self):
        """Load threat intelligence databases"""
        # Load CVE database
        self.cve_database = self._fetch_cve_database()

        # Load MITRE ATT&CK framework
        self.mitre_attack = self._fetch_mitre_attack()

        # Load exploit patterns
        self.exploit_patterns = self._load_exploit_patterns()

        self.logger.info(f"Loaded {len(self.cve_database)} CVEs and {len(self.exploit_patterns)} exploit patterns")

    def correlate_vulnerabilities(self, scan_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Advanced vulnerability correlation using ML"""

        # Extract features from scan results
        features_matrix = self._extract_vulnerability_features(scan_results)

        # Perform semantic clustering
        clusters = self._cluster_vulnerabilities(features_matrix, scan_results)

        # Identify attack chains
        attack_chains = self._identify_attack_chains(clusters, scan_results)

        # Calculate correlation scores
        correlation_scores = self._calculate_correlation_scores(clusters, attack_chains)

        # Generate threat vectors
        threat_vectors = self._generate_threat_vectors(clusters, attack_chains)

        return {
            'vulnerability_clusters': clusters,
            'attack_chains': attack_chains,
            'correlation_scores': correlation_scores,
            'threat_vectors': threat_vectors,
            'total_vulnerabilities': len(scan_results),
            'critical_paths': self._identify_critical_paths(attack_chains),
            'remediation_priority': self._calculate_remediation_priority(threat_vectors)
        }

    def _extract_vulnerability_features(self, scan_results: List[Dict[str, Any]]) -> np.ndarray:
        """Extract ML features from vulnerability data"""
        features = []

        for result in scan_results:
            feature_vector = []

            # Basic vulnerability features
            feature_vector.extend([
                result.get('risk_score', 0.0),
                len(result.get('mitre_tactics', [])),
                1 if result.get('success', False) else 0,
                len(result.get('parsed_data', {}))
            ])

            # Tool-specific features
            tool_name = result.get('tool_name', '')
            tool_features = self._get_tool_specific_features(tool_name, result)
            feature_vector.extend(tool_features)

            # CVE-based features
            cve_features = self._extract_cve_features(result)
            feature_vector.extend(cve_features)

            # Network/service features
            network_features = self._extract_network_features(result)
            feature_vector.extend(network_features)

            # Semantic features from descriptions
            semantic_features = self._extract_semantic_features(result)
            feature_vector.extend(semantic_features)

            features.append(feature_vector)

        # Normalize features
        scaler = StandardScaler()
        features_matrix = scaler.fit_transform(features)

        return features_matrix

    def _get_tool_specific_features(self, tool_name: str, result: Dict[str, Any]) -> List[float]:
        """Extract tool-specific features"""
        features = []

        if tool_name in ['nmap', 'masscan']:
            # Network scanning features
            parsed_data = result.get('parsed_data', {})
            features.extend([
                len(parsed_data.get('open_ports', [])),
                len(parsed_data.get('services', [])),
                1 if 'vulnerable_services' in parsed_data else 0
            ])
        elif tool_name in ['nikto', 'gobuster', 'ffuf']:
            # Web application features
            features.extend([
                result.get('risk_score', 0) * 0.1,
                len(result.get('raw_output', '').split('\n')),
                1 if 'sql injection' in result.get('raw_output', '').lower() else 0
            ])
        elif tool_name in ['sqlmap', 'sqlninja']:
            # Database security features
            parsed_data = result.get('parsed_data', {})
            features.extend([
                len(parsed_data.get('databases', [])),
                len(parsed_data.get('tables', [])),
                parsed_data.get('exploitation_success', 0)
            ])
        else:
            # Generic features
            features.extend([0.0, 0.0, 0.0])

        return features

    def _extract_cve_features(self, result: Dict[str, Any]) -> List[float]:
        """Extract CVE-based features"""
        features = []

        # Look for CVE references in the result
        raw_output = result.get('raw_output', '').lower()
        cve_pattern = r'cve-\d{4}-\d{4,7}'
        cves_found = len([cve for cve in self.cve_database.keys() if cve.lower() in raw_output])

        # CVE severity scores
        max_cvss = 0.0
        avg_cvss = 0.0
        if cves_found > 0:
            cvss_scores = [self.cve_database.get(cve, {}).get('cvss', 0) 
                          for cve in self.cve_database.keys() if cve.lower() in raw_output]
            if cvss_scores:
                max_cvss = max(cvss_scores)
                avg_cvss = sum(cvss_scores) / len(cvss_scores)

        features.extend([
            cves_found,
            max_cvss,
            avg_cvss,
            1 if cves_found > 0 else 0
        ])

        return features

    def _extract_network_features(self, result: Dict[str, Any]) -> List[float]:
        """Extract network-based features"""
        target = result.get('target', '')
        features = []

        # IP address features
        is_internal = 1 if any(net in target for net in ['192.168.', '10.', '172.']) else 0
        has_port = 1 if ':' in target else 0

        # Service features based on parsed data
        parsed_data = result.get('parsed_data', {})
        service_count = len(parsed_data.get('services', []))
        port_count = len(parsed_data.get('ports', []))

        features.extend([
            is_internal,
            has_port,
            service_count,
            port_count
        ])

        return features

    def _extract_semantic_features(self, result: Dict[str, Any]) -> List[float]:
        """Extract semantic features using NLP"""
        try:
            # Combine textual data
            text_data = f"{result.get('raw_output', '')} {result.get('tool_name', '')}"

            # Get semantic embeddings
            embeddings = self.semantic_analyzer(text_data)

            # Reduce dimensionality (take first 10 components)
            if isinstance(embeddings, list) and len(embeddings) > 0:
                embedding_vector = embeddings[0][0][:10].tolist()
            else:
                embedding_vector = [0.0] * 10

            return embedding_vector

        except Exception as e:
            self.logger.error(f"Error extracting semantic features: {e}")
            return [0.0] * 10

    def _cluster_vulnerabilities(self, features_matrix: np.ndarray, 
                                scan_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Cluster related vulnerabilities using ML"""

        # Perform DBSCAN clustering
        cluster_labels = self.clustering_model.fit_predict(features_matrix)

        # Organize results by cluster
        clusters = defaultdict(list)
        noise_points = []

        for idx, label in enumerate(cluster_labels):
            if label == -1:  # Noise point
                noise_points.append({
                    'result': scan_results[idx],
                    'index': idx
                })
            else:
                clusters[f'cluster_{label}'].append({
                    'result': scan_results[idx],
                    'index': idx,
                    'features': features_matrix[idx].tolist()
                })

        # Calculate cluster characteristics
        cluster_analysis = {}
        for cluster_id, cluster_data in clusters.items():
            cluster_analysis[cluster_id] = {
                'size': len(cluster_data),
                'avg_risk_score': np.mean([item['result'].get('risk_score', 0) for item in cluster_data]),
                'common_tactics': self._find_common_tactics(cluster_data),
                'attack_surface': self._analyze_attack_surface(cluster_data),
                'severity_distribution': self._calculate_severity_distribution(cluster_data)
            }

        return {
            'clusters': dict(clusters),
            'cluster_analysis': cluster_analysis,
            'noise_points': noise_points,
            'total_clusters': len(clusters)
        }

    def _identify_attack_chains(self, clusters: Dict[str, Any], 
                               scan_results: List[Dict[str, Any]]) -> List[List[str]]:
        """Identify potential attack chains using graph analysis"""

        # Build attack graph
        attack_graph = nx.DiGraph()

        # Add nodes for each vulnerability
        for result in scan_results:
            node_id = f"{result.get('tool_name')}_{result.get('target', 'unknown')}"
            attack_graph.add_node(node_id, **result)

        # Add edges based on attack relationships
        for i, result1 in enumerate(scan_results):
            for j, result2 in enumerate(scan_results):
                if i != j:
                    relationship_strength = self._calculate_attack_relationship(result1, result2)
                    if relationship_strength > 0.3:  # Threshold for relationship
                        node1 = f"{result1.get('tool_name')}_{result1.get('target', 'unknown')}"
                        node2 = f"{result2.get('tool_name')}_{result2.get('target', 'unknown')}"
                        attack_graph.add_edge(node1, node2, weight=relationship_strength)

        # Find attack paths
        attack_chains = []

        # Find all simple paths between high-value nodes
        high_value_nodes = [node for node, data in attack_graph.nodes(data=True) 
                           if data.get('risk_score', 0) >= 7.0]

        for source in high_value_nodes:
            for target in high_value_nodes:
                if source != target:
                    try:
                        paths = list(nx.all_simple_paths(attack_graph, source, target, cutoff=5))
                        attack_chains.extend(paths[:3])  # Limit to 3 paths per pair
                    except nx.NetworkXNoPath:
                        continue

        return attack_chains[:20]  # Limit total chains

    def _calculate_attack_relationship(self, vuln1: Dict[str, Any], vuln2: Dict[str, Any]) -> float:
        """Calculate relationship strength between vulnerabilities"""
        score = 0.0

        # Same target relationship
        if vuln1.get('target') == vuln2.get('target'):
            score += 0.3

        # MITRE tactic overlap
        tactics1 = set(vuln1.get('mitre_tactics', []))
        tactics2 = set(vuln2.get('mitre_tactics', []))
        if tactics1 and tactics2:
            overlap = len(tactics1.intersection(tactics2)) / len(tactics1.union(tactics2))
            score += overlap * 0.4

        # Tool category relationship
        tool1 = vuln1.get('tool_name', '')
        tool2 = vuln2.get('tool_name', '')
        if self._tools_related(tool1, tool2):
            score += 0.2

        # Risk score correlation
        risk1 = vuln1.get('risk_score', 0)
        risk2 = vuln2.get('risk_score', 0)
        if risk1 > 5.0 and risk2 > 5.0:
            score += 0.1

        return min(score, 1.0)

    def _tools_related(self, tool1: str, tool2: str) -> bool:
        """Check if two tools are related in attack chain"""
        tool_relationships = {
            ('nmap', 'nikto'): True,
            ('nmap', 'sqlmap'): True,
            ('nikto', 'sqlmap'): True,
            ('gobuster', 'nikto'): True,
            ('sqlmap', 'metasploit'): True,
            ('nmap', 'hydra'): True
        }

        return tool_relationships.get((tool1, tool2), False) or \
               tool_relationships.get((tool2, tool1), False)

    def _generate_threat_vectors(self, clusters: Dict[str, Any], 
                                attack_chains: List[List[str]]) -> List[ThreatVector]:
        """Generate comprehensive threat vectors"""
        threat_vectors = []

        # Generate vectors from clusters
        for cluster_id, cluster_info in clusters['cluster_analysis'].items():
            cluster_data = clusters['clusters'][cluster_id]

            vector = ThreatVector(
                vector_id=f"cluster_{cluster_id}",
                attack_type=self._determine_attack_type(cluster_data),
                mitre_tactics=cluster_info['common_tactics'],
                severity_score=cluster_info['avg_risk_score'],
                exploitability_score=self._calculate_exploitability(cluster_data),
                impact_score=self._calculate_impact_score(cluster_data),
                confidence_score=self._calculate_confidence_score(cluster_data),
                indicators=self._extract_indicators(cluster_data),
                related_cves=self._extract_cves(cluster_data),
                exploit_complexity=self._assess_complexity(cluster_data),
                prerequisites=self._identify_prerequisites(cluster_data)
            )

            threat_vectors.append(vector)

        # Generate vectors from attack chains
        for i, chain in enumerate(attack_chains):
            if len(chain) > 2:  # Multi-step attack chain
                vector = ThreatVector(
                    vector_id=f"chain_{i}",
                    attack_type="multi_stage_attack",
                    mitre_tactics=self._extract_chain_tactics(chain),
                    severity_score=self._calculate_chain_severity(chain),
                    exploitability_score=self._calculate_chain_exploitability(chain),
                    impact_score=self._calculate_chain_impact(chain),
                    confidence_score=0.8,  # High confidence in identified chains
                    indicators=self._extract_chain_indicators(chain),
                    related_cves=[],
                    exploit_complexity="medium",
                    prerequisites=self._identify_chain_prerequisites(chain)
                )

                threat_vectors.append(vector)

        return threat_vectors

    def _find_common_tactics(self, cluster_data: List[Dict[str, Any]]) -> List[str]:
        """Find common MITRE tactics in cluster"""
        all_tactics = []
        for item in cluster_data:
            all_tactics.extend(item['result'].get('mitre_tactics', []))

        # Find tactics that appear in at least 30% of cluster items
        tactic_counts = Counter(all_tactics)
        threshold = max(1, len(cluster_data) * 0.3)

        return [tactic for tactic, count in tactic_counts.items() if count >= threshold]

    def _fetch_cve_database(self) -> Dict[str, Any]:
        """Fetch latest CVE database"""
        # Placeholder for CVE database integration
        return {
            'cve-2023-12345': {'cvss': 9.8, 'type': 'remote_code_execution'},
            'cve-2023-54321': {'cvss': 7.5, 'type': 'sql_injection'},
            'cve-2023-11111': {'cvss': 8.1, 'type': 'privilege_escalation'}
        }

    def _fetch_mitre_attack(self) -> Dict[str, Any]:
        """Fetch MITRE ATT&CK framework data"""
        return {
            'initial_access': ['spearphishing', 'exploit_public_facing'],
            'execution': ['command_line', 'powershell', 'scripting'],
            'persistence': ['registry_run_keys', 'scheduled_tasks'],
            'privilege_escalation': ['bypass_uac', 'exploitation'],
            'defense_evasion': ['obfuscation', 'timestomp']
        }

    def _load_exploit_patterns(self) -> Dict[str, Any]:
        """Load exploit patterns database"""
        return {
            'sql_injection': {
                'indicators': ['union select', 'drop table', 'information_schema'],
                'severity': 8.5,
                'complexity': 'medium'
            },
            'rce': {
                'indicators': ['system()', 'exec()', 'eval()'],
                'severity': 9.5,
                'complexity': 'low'
            }
        }


class ThreatPredictionEngine:
    """Advanced threat prediction using ML"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("threat_prediction")

        # Prediction models
        self.attack_vector_predictor = None
        self.timeline_predictor = None
        self.success_probability_model = None

        self._initialize_prediction_models()

    def predict_attack_vectors(self, correlation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict likely attack vectors and progression"""

        threat_vectors = correlation_data.get('threat_vectors', [])
        attack_chains = correlation_data.get('attack_chains', [])

        predictions = {
            'most_likely_attacks': self._predict_attack_likelihood(threat_vectors),
            'attack_progression': self._predict_attack_progression(attack_chains),
            'success_probabilities': self._calculate_success_probabilities(threat_vectors),
            'timeline_estimates': self._estimate_attack_timelines(attack_chains),
            'defensive_recommendations': self._generate_defense_recommendations(threat_vectors)
        }

        return predictions

    def _predict_attack_likelihood(self, threat_vectors: List[ThreatVector]) -> List[Dict[str, Any]]:
        """Predict likelihood of different attack vectors"""
        predictions = []

        for vector in threat_vectors:
            # Calculate likelihood based on multiple factors
            likelihood_score = (
                vector.severity_score * 0.3 +
                vector.exploitability_score * 0.4 +
                vector.confidence_score * 0.3
            )

            predictions.append({
                'vector_id': vector.vector_id,
                'attack_type': vector.attack_type,
                'likelihood_score': likelihood_score,
                'risk_level': self._categorize_risk(likelihood_score),
                'estimated_time_to_exploit': self._estimate_exploit_time(vector),
                'required_skills': self._assess_required_skills(vector)
            })

        # Sort by likelihood
        predictions.sort(key=lambda x: x['likelihood_score'], reverse=True)

        return predictions[:10]  # Top 10 most likely attacks

    def _predict_attack_progression(self, attack_chains: List[List[str]]) -> List[Dict[str, Any]]:
        """Predict attack progression patterns"""
        progressions = []

        for i, chain in enumerate(attack_chains):
            progression = {
                'chain_id': f'progression_{i}',
                'attack_path': chain,
                'progression_likelihood': self._calculate_progression_likelihood(chain),
                'stages': self._analyze_attack_stages(chain),
                'detection_opportunities': self._identify_detection_points(chain),
                'critical_junctions': self._find_critical_junctions(chain)
            }

            progressions.append(progression)

        return progressions

    def _calculate_success_probabilities(self, threat_vectors: List[ThreatVector]) -> Dict[str, float]:
        """Calculate success probabilities for threat vectors"""
        probabilities = {}

        for vector in threat_vectors:
            # Base probability from exploitability
            base_prob = vector.exploitability_score / 10.0

            # Adjust for complexity
            complexity_modifier = {
                'low': 1.2,
                'medium': 1.0,
                'high': 0.7
            }.get(vector.exploit_complexity, 1.0)

            # Adjust for prerequisites
            prereq_modifier = max(0.3, 1.0 - (len(vector.prerequisites) * 0.1))

            final_probability = min(1.0, base_prob * complexity_modifier * prereq_modifier)
            probabilities[vector.vector_id] = final_probability

        return probabilities


class ExplainableAIEngine:
    """Explainable AI for security decision transparency"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("explainable_ai")

    def generate_explanations(self, predictions: Dict[str, Any]) -> Dict[str, Any]:
        """Generate human-readable explanations for AI decisions"""

        explanations = {
            'attack_likelihood_explanations': self._explain_attack_likelihood(
                predictions.get('most_likely_attacks', [])
            ),
            'progression_explanations': self._explain_attack_progressions(
                predictions.get('attack_progression', [])
            ),
            'risk_factor_analysis': self._analyze_risk_factors(predictions),
            'decision_tree': self._generate_decision_tree(predictions),
            'confidence_intervals': self._calculate_confidence_intervals(predictions),
            'alternative_scenarios': self._generate_alternative_scenarios(predictions)
        }

        return explanations

    def _explain_attack_likelihood(self, likely_attacks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate explanations for attack likelihood rankings"""
        explanations = []

        for attack in likely_attacks:
            explanation = {
                'attack_id': attack['vector_id'],
                'primary_reasons': self._identify_primary_factors(attack),
                'risk_contributors': self._analyze_risk_contributors(attack),
                'comparative_analysis': self._compare_to_baseline(attack),
                'mitigation_impact': self._assess_mitigation_impact(attack),
                'explanation_text': self._generate_explanation_text(attack)
            }

            explanations.append(explanation)

        return explanations

    def _generate_explanation_text(self, attack: Dict[str, Any]) -> str:
        """Generate human-readable explanation"""
        likelihood = attack['likelihood_score']
        attack_type = attack['attack_type']
        risk_level = attack['risk_level']

        if likelihood > 8.0:
            urgency = "immediate attention required"
        elif likelihood > 6.0:
            urgency = "high priority for remediation"
        elif likelihood > 4.0:
            urgency = "should be addressed soon"
        else:
            urgency = "lower priority but still important"

        explanation = f"""
        This {attack_type} attack vector has a {risk_level} risk level with a likelihood score of {likelihood:.2f}.

        Key factors contributing to this assessment:
        • Exploitability: {'High' if likelihood > 7 else 'Medium' if likelihood > 4 else 'Low'}
        • Technical complexity: {attack.get('required_skills', 'Unknown')}
        • Estimated time to exploit: {attack.get('estimated_time_to_exploit', 'Unknown')}

        Recommendation: This vulnerability {urgency} based on the assessed risk and likelihood of exploitation.
        """

        return explanation.strip()

# Export the AI orchestration classes
print("Phase 3 AI Orchestration Engine created successfully!")
print("Components: VulnerabilityCorrelationEngine, ThreatPredictionEngine, ExplainableAIEngine")
